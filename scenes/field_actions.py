"""Field abilities in play: what an out-of-combat ability does, by its function (engine/field.py, data/rules/field.yaml).

Each use is one deliberate act with an immediate result. The engine decides the result; the model only describes it.
State lives in player.field: cd (ability id -> game minute it is ready), camp, haste, edge, shadow, scouted, lit, shows."""

import hashlib
import random
import re
from collections import Counter

from engine import regard                                   # (f480)
from engine import actor, arcs, clock, dungeons, encounters, field, forge, inventory as inv, items, money, pools, pulse, purse, questions
from engine.field import F, tier_value
from ui import console
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written

LIGHT_WORDS = ("light", "glow", "illumin", "flame", "lantern", "radian", "torch", "shine", "luminous", "ember", "spark")
DARK_PENALTY_DEFAULT = 20
BODY = "body:"                                                           # (f1088) the handle of a body lying here, in a search's seek


def _corpse_cast_subject(spell, source):
    """The direct object of an affirmative cast, using the ability's actual prepared name."""
    if not isinstance(source, str):
        return ""
    line = source.strip().rstrip(".!").strip()
    spell = re.escape(spell)
    cast = rf"(?:I\s+)?(?:cast|use|invoke|channel)\s+{spell}"
    question = r"(?:question|ask|speak\s+(?:with|to))"
    before = rf"{cast}\s+(?:on|upon|to\s+{question})|(?:with|using)\s+{spell},?\s+(?:I\s+)?{question}"
    direct = re.fullmatch(rf"(?:{before})\s+(.+)", line, re.I)
    if direct:
        return direct[1]
    after = re.fullmatch(rf"(?:I\s+)?{question}\s+(.+?)\s+(?:using|with)\s+{spell}", line, re.I)
    return after[1] if after else ""


def _body_words(words):
    return re.sub(r"^(?:(?:a|an|the|this|that)\s+)+", "", words.strip().casefold())


def _named_bodies(words, site, landmark, bodies):
    subject = _body_words(words)
    corpse = r"(?:body|corpse|remains)"
    site_label = r"(?:(?:quest|contract)\s+)?site"
    where = rf"(?:{site_label}|{re.escape(_body_words(landmark))})"
    if re.fullmatch(rf"{site_label}\s+{corpse}|{corpse}\s+(?:at|by|beside|from)\s+(?:the\s+)?{where}", subject):
        return [site]
    if re.fullmatch(corpse, subject):
        return [site, *bodies]
    name = re.sub(rf"^{corpse}\s+of\s+(?:the\s+)?", "", subject)
    name = re.sub(rf"(?:['’]s)?\s+{corpse}$", "", name).removeprefix("dead ")
    return [b for b in bodies if name in {b["name"].casefold(), b["creature"].replace("_", " ").casefold()}]


class FieldActionsBase:
    def prepare_ability(self, intent, text):
        if intent.item.startswith("threshold:"):
            from engine import invitations, loadout
            prepared = loadout.prepared(self.player_of(self.acting).character)
            if any(a.id == intent.ability and a.field_use == "expected_guest" and not self.field_ready_in(a) for a in prepared):
                invitations.prepare_door(self, self.acting, intent.item, text)

    def offer_crossings(self, places, abilities):
        from engine import crossings, loadout
        state = self.player_of(self.acting)
        known = [a for a in loadout.prepared(state.character) if a.field_use == "chalk_door"]
        if known:
            walls = crossings.walls(self, self.acting)
            targets = ", ".join(f"{w['id']} = {w['label']}" for w in walls) or "(none)"
            for a in known:
                abilities.append(f"{a.id}: {a.name}. Drawing a door on a wall casts this ability. For item, copy the wall's id. "
                                 f"Only these walls have a known far side: {targets}. For 'this wall' choose the sole wall if clear. "
                                 "Leave item empty for an unknown or ambiguous wall.")
        live = crossings.doors(self, self.acting)
        for w in live:
            places.append((w["id"], "a chalk door in " + w["label"]))
        if live:
            travelers = crossings.travelers_here(self, self.acting, live)
            hint = ("Using a chalk door is move: copy its id from PLACES into destination. For just opening it set seek=open, "
                    "for shutting it seek=shut. Otherwise step through. If directing one companion, put their id in target. "
                    "Anyone beside either end can use it. Companions within reach: " + (", ".join(travelers) or "(none)") + ".")
            return hint, {w["id"] for w in live}
        return "", set()

    def chalk_wall(self, intent):
        from engine import crossings
        return crossings.casting_wall(self, self.acting, intent.item)

    def field_chalk_door(self, ability, intent, text):
        from engine import crossings
        wall, reason = self.chalk_wall(intent)
        if not reason and not crossings.draw(self, wall):
            reason = crossings.RULE["full"]
        if reason:
            console.note(reason)
            return None
        result = crossings.RULE["made"].format(wall=wall.label, minutes=crossings.RULE["minutes"])
        console.note(result)
        return result

    def offer_invitations(self, abilities):
        from engine import loadout
        for spell in loadout.prepared(self.player_of(self.acting).character):
            if spell.field_use == "expected_guest":
                from engine import invitations
                hosts = ", ".join(f"{key} = {label}" for key, label in invitations.hosts(self, self.acting))
                abilities.append(f"{spell.id}: {spell.name}. Knock to make the host remember inviting your group. "
                                 "For a building's door, copy its threshold id into item and leave target empty. "
                                 f"For a person at your door, use their id in target. Choices: {hosts or '(none)'}.")

    def field_expected_guest(self, ability, intent, text):
        from engine import invitations
        door = intent.item or intent.target
        result = invitations.knock(self, self.acting, door)
        console.note(result or invitations.refusal(self, self.acting, door) or "No one answers your knock.")
        return result

    def cross_chalk_door(self, actor_id, wall_id="", traveler="", mode=""):
        from engine import crossings, ledger
        wall, reason = crossings.traversable(self, actor_id, wall_id, traveler)
        if reason:
            self.refuse_for(actor_id, reason)
            return False
        if mode in ("open", "shut", "close"):
            crossings.swing(self, wall, mode == "open")
            console.note(crossings.RULE["opened" if mode == "open" else "shut"])
            return True
        state = self.player_of(actor_id)
        place_id, spot = wall.beyond
        feature = self.store.load_entity(spot) if spot else None
        place = feature.name if feature else self.world.places[place_id].name
        if traveler and traveler != actor_id:
            name = crossings.send_companion(state, traveler, wall.beyond)
            if not name:
                self.refuse_for(actor_id, crossings.RULE["unable"])
                return False
        else:
            name = state.character.name
            self.end_conversation()
            if place_id != state.location:
                self.enter(place_id)
            elif feature:
                self.reach_part(feature)
        crossings.swing(self, wall, True)
        said = crossings.RULE["through"].format(name=name, place=place)
        ledger.add("moved", ref=spot or place_id, who=traveler or actor_id, say=said)
        console.note(said)
        self.store.save_player(state, actor_id)
        return True

    def quarry_perks(self):
        from engine import quarry
        return [p for p in self.player_of(self.acting).character.passives if p.mechanic in quarry.PERKS]

    def offer_quarry(self, text: str, shown: list, limit: int) -> dict[str, str]:
        from engine import candidates, quarry
        perks = self.quarry_perks()
        if not perks:
            return {}
        choices = self.quarry_choices(self.acting)
        counts = Counter(c["label"].casefold() for c in choices)
        unique = {c["label"]: c["token"] for c in choices if counts[c["label"].casefold()] == 1}
        labels = list(unique)
        if len(labels) > limit:
            mentioned = candidates.words(text)
            labels = sorted(labels, key=lambda label: len(mentioned & candidates.words(label)), reverse=True)[:limit]
        for perk in perks:
            if perk.mechanic == quarry.KEY:
                hint = ("For the direction to the current quarry, set seek=bearing. "
                        "Only if asked to mark one, copy its label into item. Leave item empty if unclear.")
            else:
                hint = ("To mark a creature, copy its label into item. To take it alive, set seek=mercy. "
                        "To allow a killing blow again, set seek=lethal. Leave item empty for the current quarry.")
                if self.combat:
                    hint += (" If the player also asks to strike, use the attack or weapon ability itself, "
                             "with seek=mercy and its intended target id.")
            shown.append(f"{perk.mechanic}: {perk.name}. {hint} Labels: {', '.join(labels) or '(none)'}.")
            if perk.mechanic == quarry.MERCY and not self.combat:
                from engine import mercy
                custody = mercy.custody_choices(self, self.acting)
                if custody:
                    options = ", ".join(f"{key} = {label}" for key, label in custody.items())
                    shown.append(f"{perk.mechanic}: To bind or escort the quarry, set seek=custody and copy its target id: {options}.")
        return {label.casefold(): unique[label] for label in labels}

    def quarry_read_item(self, intent, labels):
        from engine import quarry
        if intent.ability == quarry.MERCY and getattr(intent, "seek", "") in ("mercy", "lethal"):
            if intent.item.strip():
                return labels.get(intent.item.strip().casefold(), "unavailable")
            return self.quarry_token(self.acting, self.player_of(self.acting).quarry_ref)
        return labels.get(intent.item.strip().casefold(), "")

    def on_quarry_read(self, intent) -> None:
        from engine import quarry
        state = self.player_of(self.acting)
        if not self.owns(intent.ability):
            self.refuse("You have not learned that quarry perk.")
            return
        if intent.seek == "custody" and intent.ability == quarry.MERCY and not self.combat:
            from engine import mercy
            mercy.take_into_custody(self, self.acting, intent.target)
        elif intent.seek == "bearing" and intent.ability == quarry.KEY:
            console.note(f"Quarry · {quarry.bearing(self, self.acting) or 'No bearing'}" if state.quarry_ref else "No quarry marked.")
        elif intent.seek in ("mercy", "lethal") and intent.ability == quarry.MERCY:
            if intent.item != self.quarry_token(self.acting, state.quarry_ref):
                selected = next((key for key, _ in quarry.choices(self, self.acting)
                                 if key.startswith("sight:") and self.quarry_token(self.acting, key) == intent.item), None)
                if not selected or not quarry.mark(self, self.acting, selected):
                    console.action_result("That creature is no longer in sight.", facts={"available": False, "refused": True})
                    return
            if not state.quarry_ref:
                console.action_result("Choose a quarry first.", facts={"available": False, "refused": True})
                return
            state.mercy_ref = state.quarry_ref if intent.seek == "mercy" else ""
            self.store.save_player(state, self.acting)
            console.action_result("You mean to take your quarry alive." if state.mercy_ref else "Your next blow may kill your quarry.",
                                  facts={"take_alive": bool(state.mercy_ref)})
        elif not intent.seek:
            self.mark_quarry(self.acting, intent.item)
        else:
            self.refuse("That choice is unavailable for this quarry perk.")

    @staticmethod
    def quarry_token(actor_id: str, key: str) -> str:
        # (c121) A stale button cannot select a new occupant or disclose an unknown track maker.
        return hashlib.sha256(f"{actor_id}/{key}".encode()).hexdigest()[:24]

    def quarry_choices(self, actor_id: str) -> list[dict]:
        from engine import quarry
        return [{"label": label, "token": self.quarry_token(actor_id, key)} for key, label in quarry.choices(self, actor_id)]

    def quarry_data(self, actor_id: str) -> dict:
        from engine import quarry
        state = self.player_of(actor_id)
        choices = self.quarry_choices(actor_id)
        seen = self.quarry_token(actor_id, "sight:" + state.quarry_ref)
        label = next((choice["label"] for choice in choices if choice["token"] == seen), "")
        return {"marked": bool(state.quarry_ref), "take_alive": bool(state.mercy_ref),
                "label": label, "bearing": quarry.bearing(self, actor_id), "choices": choices}

    def mark_quarry(self, actor_id: str, token: str) -> None:
        from engine import quarry, world_perks
        tracking = world_perks.owns(self.player_of(actor_id).character, quarry.KEY)
        if not tracking and not world_perks.owns(self.player_of(actor_id).character, quarry.MERCY):
            console.action_result("You haven't learned to mark a quarry.", facts={"quarry_marked": False, "refused": True})
            return
        choices = quarry.choices(self, actor_id)
        if not token:
            if choices:
                prompt = "Name the creature or describe the tracks you want to mark." if tracking else "Name the creature you want to mark."
                console.note(prompt + " In sight: " + ", ".join(dict.fromkeys(label for _, label in choices)) + ".")
            else:
                console.note("No creature or tracks in sight." if tracking else "No creature in sight.")
            return
        selected = next(((key, label) for key, label in choices if self.quarry_token(actor_id, key) == token), None)
        if selected is None or not quarry.mark(self, actor_id, selected[0]):
            console.action_result("You can no longer see that creature or those tracks." if tracking else "That creature is no longer in sight.",
                                  facts={"quarry_marked": False, "refused": True})
            return
        result = f"Quarry · {quarry.bearing(self, actor_id) or 'No bearing'}" if tracking else "Quarry marked."
        # (c171) The recovered choice has the label this character saw, which can be only a set of tracks.
        console.action_result(result, facts={"quarry_marked": True, "quarry_label": selected[1]})

    # ---------- bookkeeping ----------

    @property
    def fld(self) -> dict:
        return self.player.field

    def ensure_field_uses(self) -> None:
        """Older characters: give each non-combat ability its function, once."""
        c = self.player.character
        if field.classify(c):
            self.store.save_player(self.player)

    def field_ready_in(self, ability) -> int:
        return field.ready_in(self.fld, ability, self.minutes)             # (f503) the rule in engine/field.py, the fight service's too

    def field_cooldown_start(self, ability) -> None:
        field.start_cooldown(self.fld, ability, self.minutes)

    # ---------- dispatch ----------

    def field_precheck(self, ability, intent, text: str, *, lure=False) -> str | None:
        """A reason the ability cannot be used right now, or None. Nothing is spent when this refuses."""
        wait = self.field_ready_in(ability)
        if wait:
            return f"{ability.name} needs {clock.describe_duration(wait)} more before you can do it again."
        if lure:
            return None
        fn = ability.field_use
        if fn == "expected_guest":
            from engine import invitations
            return invitations.refusal(self, self.acting, intent.item or intent.target)
        if fn == "chalk_door":
            return self.chalk_wall(intent)[1] or None
        if fn in ("read_the_room", "intimidate", "pickpocket") and not self.influence_target(intent):
            return "There's no one here to work on. Say who you mean."
        if fn == "pickpocket" and self.fld.get("picked", {}).get(self.influence_target(intent).id) == clock.day(self.minutes):
            return "You've already tried them today. Their guard is up."
        if fn == "bind_beast":
            return f"{ability.name} is used in a fight, on a creature you face. Wound one first, or hit it with all you have."
        if fn == "speak_corpse":
            state = self.store.load_place(self.player_of(self.acting).location)
            _, _, reason = self.speaking_body(self.acting, ability, intent, text, self.keep_bodies(state.bodies))
            return reason
        if fn == "shelter" and not (self.place.danger or self.player.delve):
            return "There's no need to make camp here. This place already has shelter."
        if fn == "influence" and not self.influence_target(intent):
            return "There's no one here to work on. Say who you mean."
        if fn == "showmanship":
            if not self.present:
                return "There's no audience here."
            if self.fld.get("shows", {}).get(self.show_key()):
                return "They've already had your act today in this place. Try another crowd, or another day."
        return None

    def field_apply(self, ability, intent, text: str) -> str | None:
        """Carry out the function. Returns what happened (for the narrator), or None if nothing came of it (refund)."""
        handler = getattr(self, f"field_{ability.field_use}", None)
        if not handler:
            return None
        existing = self.fld.copy() if ability.resource.value == "mana" else None
        out = handler(ability, intent, text)
        if out is not None:
            if existing is not None:
                from engine import magic_sense
                magic_sense.mark_effects(self, self.acting, existing)
            self.field_cooldown_start(ability)
        return out

    # ---------- scout ----------


    def field_detect_magic(self, ability, intent, text: str) -> str:
        from engine.magic_sense import sensed, sources
        nearby = ["yourself" if source == "you" else source for source in sources(self, self.acting)]
        places = ", ".join(nearby[:-1]) + " and " + nearby[-1] if len(nearby) > 1 else "".join(nearby)
        result = f"You sense magic coming from {places}." if places else "You sense no active magic nearby."
        console.note(result)
        me = self.player_of(self.acting)
        for lock in sensed(me, self.place_state()) if not me.delve and not me.road else ():
            self.lock_told(lock)                        # (f1052)
        return result

    def field_scout(self, ability, intent, text: str) -> str | None:
        self.advance(5)
        d = self.dungeon_here()
        lit = any(w in f"{ability.name} {ability.description} {' '.join(ability.tags)}".lower() for w in LIGHT_WORDS)
        if d:
            nxt = dungeons.next_chamber(d)
            if nxt is None:
                console.note("There's nothing left below to look for. The place is cleared to the bottom.")
                return None
            f, c = nxt
            ch = d["floors"][f]["chambers"][c]
            self.fld["scouted"] = {"dungeon": d["id"], "pos": [f, c]}
            seen = self.describe_chamber(ch, d, f, c)
            if lit and self.is_dark_theme(d):
                self.fld["lit"] = {"dungeon": d["id"], "until": self.minutes + F["scout"]["light_minutes"]}
                seen += " Your light holds the dark back for a while."
            console.note(f"You scout ahead: {seen}")
            return f"They scout ahead of them in {d['name']} and learn exactly this: {seen} Describe how they sense it, without adding anything."
        if self.place.danger:
            roster = encounters.ensure_roster(self.store, self.world, self.player.location)
            if not roster:
                console.note("You read the land and find nothing to fear here.")
                return "They read the land and find it quiet. Describe it, adding nothing."
            names = ", ".join(self.world.bestiary[r].name.lower() for r in roster)
            console.note(f"You read the signs. Things that live here: {names}.")
            return f"They survey the wild around them and find signs of: {names}. Describe the signs only, nothing else."
        roles = sorted({n.role.replace("_", " ") for n in self.present if n.role})
        if not roles:
            console.note("You look the place over and see no one about.")
            return "They look the place over and see no one about."
        console.note(f"You size up the room: {', '.join(roles)}.")
        return f"They size up who is here by how they carry themselves: {', '.join(roles)}. Describe only what they notice."

    def describe_chamber(self, ch: dict, d: dict, f: int = -1, c: int = -1) -> str:
        kind = ch["kind"]
        if kind == "fight":
            name = self.world.bestiary[ch["creature"]].name.lower()
            if ch.get("boss"):
                return f"the master of this place waits ahead ({d['boss_name']}), with its guard."
            n = ch["count"]
            return f"{n} {name}{'' if n == 1 else 's'} hold the next chamber."
        return {"trap": "the next chamber is trapped, but you see the trigger and will step around it.",
                "cache": "a cache lies hidden in the next chamber" + (", and it's locked." if (f >= 0 and self.cache_locked(d, f, c)) else "."),
                "rest": "the next chamber is quiet and empty, a safe place to rest."}.get(kind, "nothing of note ahead.")

    # ---------- shelter ----------

    def camp_pos(self):
        dv = self.player_of(self.acting).delve
        return [dv["floor"], dv["chamber"]] if dv else None

    def camp_active(self) -> bool:
        camp = self.fld.get("camp")
        return bool(camp and camp["loc"] == self.player_of(self.acting).location and camp["until"] > self.minutes
                    and camp["pos"] == self.camp_pos())

    def plain_camped(self) -> bool:
        """(f1058) Whether the camp here is a plain one, which a wait's chance meeting still finds."""
        return bool((self.fld.get("camp") or {}).get("plain"))

    def plain_camp(self) -> dict:
        """(f716) The plain camp's numbers (field.yaml plain_camp)."""
        return dict(F.get("plain_camp") or {})

    def make_plain_camp(self) -> None:
        """(f716) A plain camp, made for the night's sleep in the wilds: its time, told; the full night's rest, found less often."""
        self.advance(int(self.plain_camp()["minutes"]))
        self.fld["camp"] = {"loc": self.player_of(self.acting).location, "pos": self.camp_pos(), "until": self.minutes + int(self.plain_camp()["lasts_minutes"]),
                            "plain": True}
        self.told("camp_made")

    def camp_asked(self, text: str) -> bool:
        """(f716) The line asks to make camp here: the wilds, no delve, no room held, no camp standing."""
        from engine import world_improv
        return bool(self.place.danger and not self.player_of(self.acting).delve and not self.has_room() and not self.camp_active()
                    and world_improv.asks_camp(text))

    def field_shelter(self, ability, intent, text: str) -> str | None:
        self.advance(15)
        self.fld["camp"] = {"loc": self.player.location, "pos": self.camp_pos(), "until": self.minutes + F["shelter"]["lasts_minutes"]}
        console.note("You make camp. You can rest here undisturbed, and if you sleep you'll wake fully restored.")
        return "They set up a safe camp using it, a hidden, defensible place to rest. Describe the camp coming together."

    # ---------- haste ----------

    def field_haste(self, ability, intent, text: str) -> str | None:
        self.fld["haste"] = {"until": self.minutes + F["haste"]["expires_minutes"], "tier": ability.tier.value}
        console.note("Your legs feel light. Set out within the hour and your next journey will be quicker and easier.")
        return "They gather themselves to move fast; the next stretch of road will go quickly. Describe the surge."

    def take_haste(self, walk: int) -> tuple[int, float]:
        """On setting out: shorten the walk and ease the fatigue. Returns (walk, fatigue factor)."""
        h = self.fld.get("haste")
        if not h:
            return walk, 1.0
        if h["until"] <= self.minutes:
            self.fld.pop("haste", None)
            return walk, 1.0
        if walk < 30:
            return walk, 1.0          # too short a trip to spend it on
        self.fld.pop("haste", None)
        cut = tier_value(F["haste"]["travel_cut_percent"], h["tier"])
        fat = tier_value(F["haste"]["fatigue_cut_percent"], h["tier"])
        faster = max(1, round(walk * (1 - cut / 100)))
        console.note(f"Your quickened step saves {clock.describe_duration(walk - faster)} on the road.")
        return faster, 1 - fat / 100

    # ---------- influence ----------

    def influence_target(self, intent):
        target = getattr(intent, "target", "")
        npc = next((n for n in self.present if n.id == target), None) or \
            (self.partner if self.partner in self.present else None) or \
            (self.present[0] if len(self.present) == 1 else None)
        return npc

    def field_influence(self, ability, intent, text: str) -> str | None:
        npc = self.influence_target(intent)
        if not npc:
            return None
        day = clock.day(self.minutes)
        tier = ability.tier.value
        done = self.fld.setdefault("infl_day", {})
        gain = 0 if done.get(npc.id) == day else tier_value(F["influence"]["trust_gain"], tier)
        done[npc.id] = day
        bonus = tier_value(F["influence"]["next_check_bonus"], tier)
        self.fld["edge"] = {"npc": npc.id, "bonus": bonus, "until": self.minutes + 120}
        if gain:
            regard.step(npc, self.acting, gain, cause="won over", minute=self.minutes)   # (f480)
            self.store.save_npc(npc)
        console.note(f"{cap_first(npc.label(self.acting))} warms to you." if gain else
                     f"{cap_first(npc.label(self.acting))} is already as won over as you can make them today, but they're listening.")
        return (f"They bring {ability.name} to bear on {npc.label(self.acting)}, who softens toward them and is more willing to listen. "
                "Describe the effect on the person, subtly, without having them agree to anything yet.")

    def spend_edge(self, check: str, npc) -> None:
        e = self.fld.get("edge")
        if e and npc is not None and e["npc"] == npc.id:
            from engine import checks
            if check in e.get("only", checks.SOCIAL):
                self.fld.pop("edge", None)

    # ---------- shadow ----------

    def field_shadow(self, ability, intent, text: str) -> str | None:
        self.fld["shadow"] = {"until": self.minutes + F["shadow"]["expires_minutes"], "tier": ability.tier.value}
        if self.dungeon_here() or self.player.delve:
            console.note("You fade into the dark. You can slip past the next creature you meet in here.")
        elif self.place.danger:
            console.note("You become hard to find. The next thing that would find you here passes by.")
        else:
            console.note("You become hard to notice. Your next attempt to go unseen is much easier.")
        return "They slip into the background, hard to notice. Describe how they fade from sight."

    def shadow_active(self) -> bool:
        s = self.fld.get("shadow")
        if s and s["until"] <= self.minutes:
            self.fld.pop("shadow", None)
            return False
        return bool(s)

    def use_shadow(self) -> None:
        self.fld.pop("shadow", None)

    # ---------- pass without trace (an exploration buff, f247) ----------

    def field_pass_without_trace(self, ability, intent, text: str) -> str | None:
        self.fld["traceless"] = {"until": self.minutes + F["pass_without_trace"]["lasts_minutes"]}
        who = "you and those with you" if getattr(self.player, "party", None) else "you"
        console.note(f"For the next hour {who} move quietly together, and stay much harder to spot.")
        return "A hush falls over them and their tracks seem to vanish behind them. Describe how they pass without trace."

    def traceless(self) -> bool:
        t = self.fld.get("traceless")
        if t and t["until"] <= self.minutes:
            self.fld.pop("traceless", None)
            return False
        return bool(t)

    # ---------- recall ----------

    def field_recall(self, ability, intent, text: str) -> str | None:
        place = self.place
        subject = f"{place.name} {' '.join(place.visible)} " + " ".join(
            self.world.places[n].name for n in self.world.neighbors(place.id) if n in self.world.places)
        subject += " " + " ".join(f"{n.label(self.acting)} {n.role}" for n in self.present)
        degree = "strong success" if ability.tier.value == "heavy" else "success"
        out = self.lore(subject, degree)
        if not out.startswith("The player recalls"):
            console.note("You search your memory, but there's nothing more you know about this place.")
            return None
        console.note("Something comes back to you. (Added to what you know.)")
        return out

    # ---------- showmanship ----------

    def show_key(self) -> str:
        return f"{self.player.location}:{clock.day(self.minutes)}"

    def field_showmanship(self, ability, intent, text: str) -> str | None:
        self.advance(20)
        self.fld.setdefault("shows", {})[self.show_key()] = 1
        degree = "strong success" if ability.tier.value == F["showmanship"]["strong_tier"] else "success"
        return self.performance(degree)

    # ---------- darkness ----------

    def is_dark_theme(self, d: dict) -> bool:
        return bool(dungeons.D["themes"].get(d["theme"], {}).get("dark"))

    def lit_now(self, d: dict) -> bool:
        lit = self.fld.get("lit")
        return bool(lit and lit["dungeon"] == d["id"] and lit["until"] > self.minutes)

    def scouted_here(self, d: dict, f: int, c: int) -> bool:
        s = self.fld.get("scouted")
        return bool(s and s["dungeon"] == d["id"] and s["pos"] == [f, c])

    def ensure_light(self, d: dict) -> None:
        """Going down into a dark place: light a torch if there's none burning."""
        if not self.is_dark_theme(d) or self.lit_now(d):
            return
        torch = inv.take(self.pack, "torch", 1)
        if torch:
            self.fld["lit"] = {"dungeon": d["id"], "until": self.minutes + dungeons.D["torch_minutes"]}
            left = sum(i.quantity for i in self.pack if i.good == "torch")
            console.note(f"You light a torch. ({left} left)")
        else:
            console.note(f"It's pitch black down here and you carry no light. You'll be feeling your way, so "
                         f"spotting traps and finding things is harder (-{dungeons.D['dark_penalty']}). A torch from a chandler fixes that.")

    def darkness_penalty(self) -> int:
        """Negative modifier to perception while down in a dark dungeon with no light and nothing scouted."""
        d = self.dungeon_here()
        dv = self.player.delve
        if not d or not dv or not self.is_dark_theme(d) or self.lit_now(d):
            return 0
        if self.scouted_here(d, dv["floor"], dv["chamber"]):
            return 0
        return -dungeons.D["dark_penalty"]


class FieldFunctions:
    """The newer functions (data/rules/field.yaml): each is one deliberate act with an immediate, engine-decided result."""

    # ---------- trapfinder, picklock: below ----------

    def chambers_ahead(self, d: dict):
        """(floor, chamber, chamber dict) for every chamber not yet cleared, from the next one down."""
        nxt = dungeons.next_chamber(d)
        if nxt is None:
            return
        f0, c0 = nxt
        for f in range(f0, len(d["floors"])):
            chambers = d["floors"][f]["chambers"]
            for c in range(c0 if f == f0 else 0, len(chambers)):
                yield f, c, chambers[c]

    @staticmethod
    def where_chamber(f: int, c: int, first: tuple) -> str:
        return "the next chamber" if (f, c) == first else f"floor {f + 1}, chamber {c + 1}"

    def field_trapfinder(self, ability, intent, text: str) -> str | None:
        d = self.dungeon_here()
        if not d:
            console.note("There are no traps to feel out here. Save it for a dungeon.")
            return None
        ahead = list(self.chambers_ahead(d))
        if not ahead:
            console.note("It's cleared to the bottom, with no traps left to find.")
            return None
        for f, c, ch in ahead:
            if ch["kind"] == "trap" and not ch.get("disarmed"):
                ch["disarmed"] = True
                self.save_dungeon(d)
                self.advance(F["trapfinder"]["minutes"])
                where = self.where_chamber(f, c, ahead[0][:2])
                console.note(f"You feel out the trap in {where} and disarm it for good.")
                return (f"They sense a hidden trap in {where} of {d['name']} and quietly disarm it. "
                        "Describe how they find and defuse it, fitting the place.")
        console.note("You feel through the stone and find no more traps below.")
        return None

    # ---------- beastspeak ----------

    def field_beastspeak(self, ability, intent, text: str) -> str | None:
        if not self.place.danger:
            console.note("There are no wild creatures here to speak with.")
            return None
        roster = encounters.ensure_roster(self.store, self.world, self.player.location)
        beasts = [self.world.bestiary[r].name.lower() for r in roster if self.world.bestiary[r].category == "beast"]
        if not beasts:
            console.note("Nothing here will answer you. Whatever lives here isn't an animal.")
            return None
        mins = tier_value(F["beastspeak"]["calm_minutes"], ability.tier)
        self.fld["calm"] = {"loc": self.player.location, "until": self.minutes + mins}
        self.advance(5)
        console.note(f"The animals tell you what lives here: {', '.join(beasts)}. They will leave you be for {clock.describe_duration(mins)}.")
        return (f"They speak with the animals around them, who tell them of {', '.join(beasts)} nearby and agree to keep away. "
                "Describe the wordless exchange, adding no other facts.")

    def beasts_calm(self, creature) -> bool:
        c = self.fld.get("calm")
        return bool(c and c["loc"] == self.player.location and c["until"] > self.minutes and creature.category == "beast")

    # ---------- swift step ----------

    def field_swift_step(self, ability, intent, text: str) -> str | None:
        self.fld["swift"] = {"until": self.minutes + F["swift_step"]["expires_minutes"], "tier": ability.tier.value}
        console.note("You lighten your tread. Set out within the hour and you will arrive fresher, with fewer troubles on the way.")
        return "They fall into a light, careful stride that wastes nothing. Describe the quiet readiness."

    def take_swift(self, walk: int) -> float:
        """On setting out: ease the fatigue and thin out the trouble on the road. Returns the fatigue factor."""
        sw = self.fld.get("swift")
        self.journey_event_factor = 1.0
        if not sw:
            return 1.0
        if sw["until"] <= self.minutes:
            self.fld.pop("swift", None)
            return 1.0
        if walk < 30:
            return 1.0
        self.fld.pop("swift", None)
        self.journey_event_factor = 1 - tier_value(F["swift_step"]["event_cut_percent"], sw["tier"]) / 100
        console.note("Your light step keeps you fresh and the road quiet.")
        return 1 - tier_value(F["swift_step"]["fatigue_cut_percent"], sw["tier"]) / 100

    # ---------- barter ----------

    def field_barter(self, ability, intent, text: str) -> str | None:
        pct = tier_value(F["barter"]["discount_percent"], ability.tier)
        self.fld["barter"] = {"pct": pct, "until": self.minutes + F["barter"]["expires_minutes"]}
        console.note(f"You have the measure of the market. Your next purchase or sale goes {pct}% better, if you make it soon.")
        return "They settle into the easy confidence of someone about to strike a bargain. Describe it."

    def barter_pct(self) -> int:
        b = self.fld.get("barter")
        if not b:
            return 0
        if b["until"] <= self.minutes:
            self.fld.pop("barter", None)
            return 0
        return b["pct"]

    def use_barter(self) -> None:
        if self.barter_pct():
            self.fld.pop("barter", None)
            console.note("Your bargaining pays off.")

    # ---------- read the room ----------

    def field_read_the_room(self, ability, intent, text: str) -> str | None:
        npc = self.influence_target(intent)
        if not npc:
            return None
        self.advance(F["read_the_room"]["minutes"])
        t = regard.of(npc, self.acting).trust                 # (f480)
        trust = ("distrusts you" if t < 30 else "is wary of you" if t < 45 else "is neutral toward you" if t < 60
                 else "likes you" if t < 80 else "trusts you")
        mood = npc.mood or "even"
        weighs = npc.concern or "nothing you can make out"
        console.note(f"{cap_first(npc.label(self.acting))} {trust}, and their mood is {mood}. What weighs on them: {weighs}.")
        return (f"They read {npc.label(self.acting)} closely. Their mood is: {mood}. What weighs on them: {weighs}. They {trust.replace('you', 'the player')}. "
                "Describe the small signs the player notices, without having the person say any of it aloud.")

    # ---------- intimidate ----------

    def field_intimidate(self, ability, intent, text: str) -> str | None:
        npc = self.influence_target(intent)
        if not npc:
            return None
        bonus = tier_value(F["intimidate"]["bonus"], ability.tier)
        self.fld["edge"] = {"npc": npc.id, "bonus": bonus, "until": self.minutes + F["intimidate"]["expires_minutes"],
                            "only": ["intimidation"]}
        regard.step(npc, self.acting, -(F["intimidate"]["trust_cost"]), cause="intimidated", minute=self.minutes)   # (f480)
        self.store.save_npc(npc)
        console.note(f"{cap_first(npc.label(self.acting))} shrinks back from you. Your next attempt to frighten them will be far easier.")
        return (f"They bring {ability.name} to bear on {npc.label(self.acting)}, looming, letting menace do the work. Describe the person "
                "flinching, without having them yield anything yet.")

    # ---------- pickpocket ----------

    def field_pickpocket(self, ability, intent, text: str) -> str | None:
        npc = self.influence_target(intent)
        if not npc:
            return None
        P = F["pickpocket"]
        c = self.player.character
        self.fld.setdefault("picked", {})[npc.id] = clock.day(self.minutes)
        prior = self.fld.get("shadow")
        self.fld["shadow"] = {"until": self.minutes + 1, "tier": ability.tier.value}
        try:
            degree = self.resolve("stealth", None)
        finally:
            if prior:
                self.fld["shadow"] = prior
            else:
                self.fld.pop("shadow", None)
        self.advance(5)
        if degree in ("strong success", "success", "partial"):
            share = P["strong_share"] if degree == "strong success" else 1.0 if degree == "success" else P["partial_share"]
            coins = max(1, round(self.rng.randint(*P["coins_per_level"]) * max(1, c.level) * share))
            purse.move(c, coins, "theft", say="", taken_from=npc.id)   # (f803) the passage below tells the coin; the one robbed is never told
            if degree == "partial":
                regard.step(npc, self.acting, -(P["trust_loss"]["partial"]), cause="pressed", minute=self.minutes)   # (f480)
                self.store.save_npc(npc)
            console.note(f"You lift {money.fmt(coins)} from {npc.label(self.acting)}." + (" They almost felt it." if degree == "partial" else ""))
            from engine.domain_events import Pickpocketed
            self.notice(Pickpocketed(minute=self.minutes, place=self.player.location, npc=npc.id, name=npc.label(self.acting), coins=coins), npc)
            return (f"They quietly lift a purse from {npc.label(self.acting)} and walk off with {money.words(coins)}. "
                    "Describe the sleight of hand, and that the person does not notice."
                    + (" The person nearly feels it." if degree == "partial" else ""))
        regard.step(npc, self.acting, -(P["trust_loss"]["failure"]), cause="pressed", minute=self.minutes)   # (f480)
        from engine.domain_events import Pickpocketed
        self.notice(Pickpocketed(minute=self.minutes, place=self.player.location, witnesses=(npc.id,), npc=npc.id, name=npc.label(self.acting), caught=True), npc)
        console.note(f"{cap_first(npc.label(self.acting))} catches your hand. They will not forget it.")
        return (f"They reach for {npc.label(self.acting)}'s purse and are caught. Describe the person's hand closing on their wrist, "
                "and the cold look that follows. They get nothing.")

    # ---------- commune ----------

    # ---------- speak with a corpse ----------

    def keep_bodies(self, bodies: list[dict]) -> list[dict]:
        """The fallen a place still remembers: recent ones, the newest few (engine/field.py keep_bodies, the fight service's too)."""
        return field.keep_bodies(bodies, self.minutes)

    def bodies_here(self) -> list[dict]:
        state = self.store.load_place(self.player_of(self.acting).location)
        return [b for b in self.keep_bodies(state.bodies) if not b.get("asked")]

    def lying_bodies(self, actor_id: str) -> dict[str, list[dict]]:
        """(f1088) The dead lying where this character stands, by the name they had. None in a dungeon: no record says which chamber one
        fell in."""
        me, lying = self.player_of(actor_id), {}
        for b in [] if me.delve else self.keep_bodies(self.store.load_place(me.location).bodies):
            lying.setdefault(re.sub(r"\s*(?:\d+|\([^)]*\))$", "", b["name"].strip()), []).append(b)
        return lying

    def bodies_reading(self, actor_id: str) -> str:
        """(f1088) What the reader is told of the dead lying here, "" where there are none."""
        lying = self.lying_bodies(actor_id)
        if not lying:
            return ""
        rows = ", ".join(f"{name}{f' ({len(b)} of them)' if len(b) > 1 else ''} [{BODY}{name}]" for name, b in lying.items())
        return (f"\nBODIES LYING HERE: {rows}. To search, check or loot a body, use search, seek=its handle ({BODY}all when they say the bodies). "
                "Searching the area, a place or a part of it is a search of the place, not of the bodies; looking for living creatures or tracks is a "
                "hunt: both are search as before, with no handle. Skinning is harvest.")

    def search_body(self, intent, text: str) -> bool:
        """(f1088) A search of the dead lying here is of them and hunts nothing: by the handle the reader was given, or with one of them as
        the step's target (a hunt has none). Nothing is found: a fight's end gives what its dead carried, and no record holds more."""
        lying = self.lying_bodies(self.acting)
        seek, target = ((getattr(intent, k, "") or "").strip().lower() for k in ("seek", "target"))
        handle = next((s for s in (seek, target) if s.startswith(BODY)), "") or (target if target in map(str.lower, lying) else "")
        if not handle:
            return False
        plain = lambda s: {inv._stem(w) for w in re.findall(r"[a-z]+", s.lower()) if w != "the"}
        asked = plain(handle.removeprefix(BODY))
        found = [n for n in lying if plain(n) == asked] or (list(lying) if asked <= {"all"} else [n for n in lying if asked <= plain(n) or plain(n) <= asked])
        if not found:
            self.refuse("There's no such body here.")
            return True
        from engine import actions, quests
        self.advance(actions.TIME_COST["other"])
        who = " and ".join(f"the {len(lying[n])} dead {quests.plural(n)}" if len(lying[n]) > 1 else f"the dead {n}" for n in found)
        fresh = {k["creature"] for k in self.fresh_carcasses(self.store.load_place(self.player_of(self.acting).location))}
        whole = [n for n in found if fresh & {b["creature"] for b in lying[n]}]
        self.failed(self.acting, why="nothing found on the body")
        self.narrate(f"The player searches {who}, lying here, and finds nothing. [THE GAME HAS DECIDED: nothing is found.] "
                     + (f"Not yet skinned: {', '.join(whole)}. " if whole else "")
                     + "Describe the search of the dead and nothing else: no find, no tracks, no living creature.", text)
        return True

    def speaking_body(self, actor_id, ability, intent, text, bodies):
        """Select an answerable body before charging the spell, and again when it takes effect."""
        absent = "There is no body here that can still answer you."
        choose = "Say who you mean."
        fresh = [body for body in bodies if not body.get("asked")]
        target = (intent.target or "").strip()
        site_target = target.startswith("quest-site:")
        site = self.quest_site(actor_id)
        if site and not arcs.site_body(self.store.meta.seed, site[1], site[2]):
            site = None
        if site_target and (not site or target != self.site_key(site[1], site[2])):
            return None, None, absent
        if not site:
            if not fresh:
                return None, None, absent
            low = f"{target} {intent.item} {text}".lower()
            body = next((b for b in fresh if b["creature"].replace("_", " ") in low or b["name"].lower() in low), fresh[-1])
            return body, None, None

        # (c202) Only the declared recipient of the cast can yield its account or its clue.
        original = actor.actor_of(self).input_line
        subject = _corpse_cast_subject(ability.name, text if original is None else original)
        reference = _body_words(intent.item or ("" if site_target else target))
        if not subject:
            return None, None, self.SILENT
        if not reference:
            return None, None, choose
        landmark = self.site_landmark(site[1])
        direct = subject
        named = _named_bodies(subject, site, landmark, bodies)
        if not named:
            located = re.fullmatch(r"(.+?)\s+(?:beside|near|next to)\s+(.+)", subject, re.I)
            if located and len(_named_bodies(located[2], site, landmark, bodies)) == 1:
                direct = located[1]
                named = _named_bodies(direct, site, landmark, bodies)
        if len(named) != 1 or reference not in {_body_words(direct), _body_words(subject)}:
            return None, None, choose
        selected = named[0]
        if selected is site:
            return (None, site, None) if site_target else (None, None, choose)
        if site_target or selected.get("asked"):
            return None, None, choose
        if target and _body_words(target) not in (reference, selected["name"].casefold(), selected["creature"].casefold()):
            return None, None, choose
        return selected, None, None

    def field_speak_corpse(self, ability, intent, text: str) -> str | None:
        S = F["speak_corpse"]
        state = self.store.load_place(self.player_of(self.acting).location)
        state.bodies = self.keep_bodies(state.bodies)
        body, site, reason = self.speaking_body(self.acting, ability, intent, text, state.bodies)
        if reason:
            console.note(reason)
            return None
        if site:
            return self.site_body_result(*site, ability)
        body["asked"] = True
        self.store.save_place(state)
        self.advance(S["minutes"])
        age = (self.minutes - body["minute"]) / 1440
        who = body["name"].lower()
        facts = [f"it was {who}, of about level {body['level']}"]
        if age < S["stale_days"]:
            facts.append(f"it fell {clock.describe_duration(self.minutes - body['minute'])} ago, to the player's own hand")
        if age < S["fresh_days"]:
            facts.append(f"it carried {body['carried']}" if body.get("carried") else "it carried nothing of worth")
        line = "; ".join(facts)
        heard = [f"It was {who}, about level {body['level']}."]                  # (f712) the player reads sentences, the narrator the facts
        if age < S["stale_days"]:
            heard.append(f"It fell {clock.describe_duration(self.minutes - body['minute'])} ago, by your hand.")
        if age < S["fresh_days"]:
            heard.append(f"It carried {body['carried']}." if body.get("carried") else "It carried nothing of worth.")
        console.note("The dead answer. " + " ".join(heard))
        vague = " The memory is faint; describe only fragments." if age >= S["stale_days"] else ""
        return (f"They kneel by the body of {who} and ask it to speak. All they learn: {line}.{vague} "
                "Describe the whispering of the dead, adding no facts beyond these.")

    def field_commune(self, ability, intent, text: str) -> str | None:
        st = self.store.load_world_state() or {}
        live = [t for t in st.get("threads", []) if t.get("status") == "active"]
        if not live:
            console.note("You reach out, and the land is quiet. Nothing stirs.")
            return None
        live.sort(key=lambda t: -t.get("stage", 0))
        tales = []
        for t in live[: tier_value(F["commune"]["max_tales"], ability.tier)]:
            place = self.world.places.get(t.get("place"))
            tales.append(f"{t['title']}" + (f" (near {place.name})" if place else ""))
        self.advance(F["commune"]["minutes"])
        console.note("Something answers. You learn of: " + "; ".join(tales) + ".")
        return ("They reach out beyond themselves and are answered with troubles brewing nearby: " + "; ".join(tales)
                + ". Describe how the knowledge comes to them, vaguely, adding no detail beyond this.")

    # ---------- tinker ----------

    def field_tinker(self, ability, intent, text: str) -> str | None:
        made = []
        for gid, table in F["tinker"]["makes"].items():
            n = tier_value(table, ability.tier)
            if n > 0 and gid in inv.GOODS:
                self.to_pack(inv.make_good(gid, n))
                made.append(f"{n} {inv.GOODS[gid].name}" + ("s" if n > 1 and not inv.GOODS[gid].name.endswith("s") else ""))
        self.advance(F["tinker"]["minutes"])
        console.note(f"You rig up from scraps: {', '.join(made)}.")
        return f"They set to work with whatever is at hand and put together {', '.join(made)}. Describe the quick, clever work."

    # ---------- treat ----------

    @staticmethod
    def mends_nothing(c, ability, cost: float = 0.0) -> bool:
        """(f890) A heal or a field treatment outside a fight that would change nothing for the one who uses it, its target not a fallen
        creature: full health and, for a treatment, no companion fallen and no rise in the stamina shown once its cost (`cost`, taken
        from stamina when it is paid in stamina) and what it gives back are both counted."""
        if not pools.full(c, "health"):
            return False
        if ability.effect.value == "healing":
            return True
        if ability.field_use != "treat" or any(m.fallen and not m.dead for m in c.companions):
            return False
        top, now = pools.maximum(c, "stamina"), pools.current(c, "stamina")
        paid = cost if ability.resource.value == "stamina" else 0.0
        after = min(top, now - paid + top * tier_value(F["treat"]["stamina_percent"], ability.tier) / 100)
        return round(after) <= round(now)

    def field_treat(self, ability, intent, text: str) -> str | None:
        c = self.player_of(self.acting).character                 # (f890) the one on_ability checked (mends_nothing), checklist 8
        top, cur = pools.maximum(c, "health"), pools.current(c, "health")
        fallen = [m for m in c.companions if m.fallen and not m.dead]
        gain = top * tier_value(F["treat"]["heal_percent"], ability.tier) / 100
        c.health = min(top, cur + gain)
        st, st_before = pools.maximum(c, "stamina"), pools.current(c, "stamina")
        c.stamina = min(st, st_before + st * tier_value(F["treat"]["stamina_percent"], ability.tier) / 100)
        for m in fallen:
            m.fallen = False
        raised = f"{', '.join(m.name for m in fallen)} {'is' if len(fallen) == 1 else 'are'} back on {'its' if len(fallen) == 1 else 'their'} feet" if fallen else ""
        mended = pools.told_restored(c, {"health": {"before": cur, "after": c.health}, "stamina": {"before": st_before, "after": c.stamina}},
                                     raised)                       # (f890) what it mended, the companions it raised a change done
        self.advance(F["treat"]["minutes"])
        console.note("You tend your wounds." + (f" {raised}." if fallen else ""))
        return mended + "."

    # ---------- bless ----------

    def field_bless(self, ability, intent, text: str) -> str | None:
        B = F["bless"]
        self.fld["bless"] = {"bonus": tier_value(B["bonus"], ability.tier), "until": self.minutes + B["lasts_minutes"]}
        console.note(f"Favor settles on you. Every check you make for the next {clock.describe_duration(B['lasts_minutes'])} is a little likelier to go your way.")
        return "They call down favor on themselves, and something warm settles over them. Describe it quietly."

    def blessed_bonus(self) -> int:
        b = self.fld.get("bless")
        if not b:
            return 0
        if b["until"] <= self.minutes:
            self.fld.pop("bless", None)
            return 0
        return b["bonus"]

    # ---------- summon labor ----------

    def field_summon_labor(self, ability, intent, text: str) -> str | None:
        mins = tier_value(F["summon_labor"]["open_minutes"], ability.tier)
        self.fld["box"] = {"until": self.minutes + mins}
        console.note(f"A servant arrives bearing your item box. You can store and take things for {clock.describe_duration(mins)}.")
        return "They summon a servant who appears at once, carrying their chest from home. Describe the arrival."

    def box_open(self) -> bool:
        b = self.fld.get("box")
        if b and b["until"] <= self.minutes:
            self.fld.pop("box", None)
            return False
        return bool(b)

    # ---------- picklock ----------

    def cache_locked(self, d: dict, f: int, c: int) -> bool:
        ch = d["floors"][f]["chambers"][c]
        if ch["kind"] != "cache" or ch.get("picked"):
            return False
        return random.Random(f"{d['id']}:{d['made']}:{f}:{c}:lock").random() < F["picklock"]["locked_chance"]

    def field_picklock(self, ability, intent, text: str) -> str | None:
        d = self.dungeon_here()
        if not d:
            console.note("There's no lock here worth your trouble.")
            return None
        ahead = list(self.chambers_ahead(d))
        for f, c, ch in ahead:
            if self.cache_locked(d, f, c):
                ch["picked"] = True
                self.save_dungeon(d)
                self.advance(F["picklock"]["minutes"])
                where = self.where_chamber(f, c, ahead[0][:2])
                console.note(f"You work open the lock on the cache in {where}.")
                return (f"They find a locked cache in {where} of {d['name']} and work its lock open. "
                        "Describe the tumblers giving way, without saying what is inside.")
        console.note("No locked cache lies ahead.")
        return None

    # ---------- lucky ----------

    def lucky_save(self) -> str:
        """Lucky Break: the first failed check(s) of each day go your way. Returns the passive's name when one is saved."""
        per_day = int(self.has("lucky_break") or 0)
        if not per_day:
            return ""
        today = clock.day(self.minutes)
        used = self.fld.get("lucky", {})
        if used.get("day") != today:
            used = {"day": today, "n": 0}
        if used["n"] >= per_day:
            return ""
        used["n"] += 1
        self.fld["lucky"] = used
        return next((p.name for p in self.player.character.passives if p.mechanic == "lucky_break"), "Luck")

    # ---------- size up, snare ----------

    def field_size_up(self, ability, intent, text: str) -> str | None:
        d = self.dungeon_here()
        c = self.player.character
        if d:
            nxt = next(((f, k, ch) for f, k, ch in self.chambers_ahead(d)), None)
            if not nxt or nxt[2]["kind"] != "fight":
                console.note("Nothing waits in the next chamber to size up.")
                return None
            ch = nxt[2]
            gap = ch["level"] - c.level
            creature = self.world.bestiary[ch["creature"]].name.lower()
            word = ("a poor match for you" if gap <= -3 else "an even match" if gap < 3 else "a hard fight" if gap < 8 else "far beyond you")
            what = f"{ch['count']} {creature}{'' if ch['count'] == 1 else 's'} ahead, {word}"
        elif self.place.danger:
            roster = encounters.ensure_roster(self.store, self.world, self.player.location)
            if not roster:
                console.note("Nothing here is worth sizing up.")
                return None
            what = "the creatures of these parts: " + ", ".join(self.world.bestiary[r].name.lower() for r in roster)
        else:
            console.note("There's no foe here to size up.")
            return None
        self.fld["sized"] = {"loc": self.player.location, "tier": ability.tier.value,
                             "until": self.minutes + F["size_up"]["lasts_minutes"]}
        self.advance(5)
        console.note(f"You size up {what}. You've found the weak point, and the next fight here will go easier.")
        return f"They study the foe and judge it: {what}. Describe the measuring look, and that they've found where it is weakest."

    def field_snare(self, ability, intent, text: str) -> str | None:
        if not (self.place.danger or self.dungeon_here()):
            console.note("There's nothing to catch in a safe place like this.")
            return None
        self.fld["snare"] = {"loc": self.player.location, "tier": ability.tier.value,
                             "until": self.minutes + F["snare"]["lasts_minutes"]}
        self.advance(15)
        console.note("You lay your snares. The next creature you fight here will start the fight already hurt.")
        return "They lay snares and tripwires with practiced care. Describe the quiet work."

    def field_prep(self, enemies: list) -> list[str]:
        """Called as a fight begins: spend a laid snare and a found weak point on these enemies."""
        notes = []
        for key in ("sized", "snare"):
            s = self.fld.get(key)
            if not s:
                continue
            if s["until"] <= self.minutes:
                self.fld.pop(key, None)
                continue
            if s["loc"] != self.player.location:
                continue
            self.fld.pop(key, None)
            if key == "sized":
                cut = tier_value(F["size_up"]["armor_cut_percent"], s["tier"]) / 100
                for e in enemies:
                    e.armor = round(e.armor * (1 - cut))
                    e.ward = round(e.ward * (1 - cut))
                notes.append("You strike where you judged it weakest.")
            else:
                cut = tier_value(F["snare"]["hurt_percent"], s["tier"]) / 100
                for e in enemies:
                    e.hp = max(1, round(e.hp * (1 - cut)))
                notes.append("Your snares catch them, and they come at you already hurt.")
        return notes

    # ---------- revivify ----------

    def field_revivify(self, ability, intent, text: str) -> str | None:
        c = self.player.character
        down = sorted((m for m in c.companions if m.dead or m.fallen), key=lambda m: not m.dead)
        if not down:
            console.note("None of your companions needs reviving.")
            return None
        m = down[0]
        m.dead = m.fallen = False
        m.recover_at = 0
        self.advance(F["revivify"]["minutes"])
        console.note(f"{m.name} draws breath and rises, whole.")
        return f"They call {m.name} back, and it rises at their side as if nothing had happened. Describe the moment."

    # ---------- reforge, salvage, soul tether ----------

    STOP = {"the", "my", "a", "an", "of", "on", "to", "with", "use", "using", "cast", "and", "this", "that", "your", "i", "it", "in", "at", "from"}

    def pick_gear(self, text: str, pool: list, ability) -> object | None:
        """The piece the player named in what they typed (ignoring the ability's own name), or None when it is unclear."""
        skip = set(re.findall(r"[a-z']+", ability.name.lower()))
        words = [w for w in re.findall(r"[a-z]+", text.lower()) if w not in self.STOP and w not in skip and len(w) > 2]
        scored = []
        for it in pool:
            have = set(re.findall(r"[a-z]+", f"{items.display_name(it)} {it.material} {items.base_of(it).name} {items.base_of(it).label}".lower()))
            scored.append((sum(1 for w in words if w in have or w.rstrip("s") in have), it))
        scored.sort(key=lambda t: -t[0])
        if not scored or scored[0][0] == 0:
            return None
        top = [it for sc, it in scored if sc == scored[0][0]]
        if len({items.display_name(it) for it in top}) > 1:
            return None
        return scored[0][1]

    def field_reforge(self, ability, intent, text: str) -> str | None:
        c = self.player.character
        pool = [i for i in list(c.equipment.values()) + self.pack if forge.reforge_problem(i) is None]
        if not pool:
            console.note("You have nothing that can be reforged. That takes a weapon or armor with at least two rolls, never reforged before, and not legendary.")
            return None
        item = self.pick_gear(text, pool, ability)
        if item is None:
            console.note("Say which piece to reforge: " + ", ".join(items.display_name(i) for i in pool) + ".")
            return None
        console.note(f"The rolls on {items.display_name(item)}:")
        for n, p in enumerate(item.properties, 1):
            console.note(f"  {n}. {forge.prop_text(item, p)}")
        self.ask_next("reforge_keep", f"Which roll do you keep? (1-{len(item.properties)}, or 'cancel')", item=item.uid, ability=ability.id, tries=0)
        return None                             # (f460) nothing is spent until the work is done (on_answer_reforge_take, field_finish)

    def on_answer_reforge_keep(self, asked: dict, text: str):
        """(f460) Which roll to keep: a number rerolls the rest and asks whether to take them; 'cancel' or a no leaves the piece as it is;
        anything else is asked again, up to questions.TRIES lines, then the piece is left as it is."""
        d = asked["data"]
        item = self.gear_by_uid(d["item"])
        if item is None or forge.reforge_problem(item) is not None:
            return None
        said = text.lower()
        if "cancel" in said or questions.yes_no(text) is False:
            console.note("You leave it as it is.")
            return True
        m = re.search(r"\d+", said)
        if m and 1 <= int(m.group()) <= len(item.properties):
            fresh = forge.reroll(item, int(m.group()) - 1, self.rng)
            console.note("New rolls:")
            for n, p in enumerate(fresh, 1):
                console.note(f"  {n}. {forge.prop_text(item, p)}")
            self.ask_next("reforge_take", "Take the new rolls, or keep the old ones? (new / old)", item=item.uid, ability=d["ability"],
                          fresh=[p.model_dump() for p in fresh], tries=0)
            return True
        tries = d.get("tries", 0) + 1
        if tries >= questions.TRIES:
            console.note("You leave it as it is.")
            return True
        self.ask_next("reforge_keep", asked["question"], **{**d, "tries": tries})
        return True

    def on_answer_reforge_take(self, asked: dict, text: str):
        """(f460) New rolls or old: the piece is reforged either way and cannot be again; the work's cost, cooldown, minutes and telling
        come now (field_finish). An unclear line is asked again, up to questions.TRIES, then the old rolls are kept."""
        d = asked["data"]
        item = self.gear_by_uid(d["item"])
        if item is None or item.reforged:
            return None
        said = text.lower().strip()
        new = ("new" in said and "old" not in said) or said in ("n", "yes", "y", "new")
        old = ("old" in said and "new" not in said) or said in ("no", "old", "keep")
        if not new and not old:
            tries = d.get("tries", 0) + 1
            if tries < questions.TRIES:
                self.ask_next("reforge_take", asked["question"], **{**d, "tries": tries})
                return True
            old = True
        if new and not old:
            from core.models import ItemProperty
            item.properties = [ItemProperty(**p) for p in d["fresh"]]
        item.reforged = True
        self.advance(F["reforge"]["minutes"])
        console.note(f"You {'take the new rolls' if new and not old else 'keep the old rolls'}. The {items.display_name(item)} cannot be reforged again.")
        self.field_finish(d["ability"], f"They reforge {items.display_name(item)} at length, hammering and tempering it. Describe the work, "
                                        "without saying what the result is.", text)
        return True

    def gear_by_uid(self, uid: str):
        """(f460) A piece worn or carried, by its uid: how a question's data names an item across turns."""
        c = self.player.character
        return next((i for i in list(c.equipment.values()) + self.pack if i.uid == uid), None)

    def field_finish(self, ability_id: str, result: str, text: str) -> None:
        """(f460) The end of a field use whose work waited on an answer (reforging): what on_ability does when a use comes off at once,
        its cost from the pool it draws on, its cooldown, a few minutes, the save, and the narrator told what happened."""
        from engine.combat import RULES
        c = self.player.character
        ability = next((a for a in c.actives if a.id == ability_id), None)
        if ability is not None:
            pool_name = ability.resource.value
            table = "ability_cost_percent" if pool_name == "mana" else "stamina_cost_percent"
            cost = pools.reference_pool(pool_name, c.level) * RULES[table][ability.tier.value] / 100
            setattr(c, pool_name, max(0, pools.current(c, pool_name) - cost))
            self.field_cooldown_start(ability)
            self.advance(clock.OTHER_MINUTES)
        self.store.save_player(self.player)
        self.narrate((f"Outside of any fight, the player uses {ability.name}: {ability.description} " if ability is not None else "") + result, text)

    def field_salvage(self, ability, intent, text: str) -> str | None:
        c = self.player.character
        pool = [i for i in self.pack if forge.salvage_problem(i) is None]
        if not pool:
            console.note("Nothing in your pack can be broken down. It has to be a weapon or armor you aren't wearing, and not legendary.")
            return None
        item = self.pick_gear(text, pool, ability)
        if item is None:
            console.note("Say which piece to break down: " + ", ".join(items.display_name(i) for i in pool) + ".")
            return None
        yields = forge.salvage_yield(item)
        if not yields:
            console.note("There is nothing worth saving in it.")
            return None
        self.pack.remove(item)
        got = []
        for mid, n in yields:
            raw = items.make_raw(mid)
            raw.quantity = n
            self.to_pack(raw)
            got.append(f"{n} raw {items.MATERIALS[mid].name}")
        self.advance(F["salvage"]["minutes"])
        self.store.save_player(self.player)
        console.ledger(f"You break down the {items.display_name(item)}: {', '.join(got)}.")
        return f"They take {items.display_name(item)} apart piece by piece and keep the {', '.join(got)}. Describe the work."

    def field_soul_tether(self, ability, intent, text: str) -> str | None:
        c = self.player.character
        if not [m for m in c.companions if m.active]:
            console.note("You have no companion to bind.")
            return None
        self.fld["tether"] = {"until": self.minutes + F["soul_tether"]["lasts_minutes"], "heal": F["soul_tether"]["heal_percent"]}
        self.advance(F["soul_tether"]["minutes"])
        console.note("Your will runs out along the bond. In the next fight, each companion that would fall stands again once.")
        return "They close their eyes and send their will out along the bond to their companions. Describe the quiet binding."

    def tether_for(self, allies: list) -> list[str]:
        """Called as a fight begins: a Soul Tether holds the companions among these allies, once."""
        t = self.fld.get("tether")
        if not t:
            return []
        if t["until"] <= self.minutes:
            self.fld.pop("tether", None)
            return []
        pets = [a for a in allies if a.id.startswith("ally_")]
        if not pets:
            return []
        self.fld.pop("tether", None)
        for a in pets:
            a.tether = t["heal"]
        return ["Your Soul Tether binds your companions. If one of them falls, they'll get back up once."]

    # ---------- word of recall ----------

    def note_town(self, place_id: str) -> None:
        """Remember the settlements you have stood in, most recent last."""
        town = pulse.town_of(self.world, place_id)
        if not (pulse.settled(self.world, place_id) and pulse.settled(self.world, town)):
            return                                                       # (f735) a road stop or a dungeon's mouth is no town
        towns = self.player_of(self.acting).field.setdefault("towns", [])
        if town in towns:
            towns.remove(town)
        towns.append(town)

    def town_behind(self, actor_id: str, record=None) -> str:
        """(f735) The newest town this character stood in that is on the map, settled and not where they stand, or '' (an older save's
        stop or dungeon's mouth is passed over)."""
        rec = self.player_of(actor_id) if record is None else record     # (f736) a saved character's record: the open reads every one
        here = pulse.town_of(self.world, rec.location)
        return next((t for t in reversed(rec.field.get("towns", [])) if t != here and pulse.settled(self.world, t)), "")

    def field_word_of_recall(self, ability, intent, text: str) -> str | None:
        dest = self.town_behind(self.acting)
        if not dest:
            console.note("There's no town behind you to return to yet.")
            return None
        if self.mentor_troll_comes("leaving"):
            return None
        self.advance(F["word_of_recall"]["minutes"])
        self.end_conversation()
        self.last_spoken = None
        self.player.delve = None
        self.enter(dest)
        console.note(f"The world folds, and you stand in {self.world.places[dest].name}.")
        return (f"They speak the word and the world folds around them; they step out in {self.place.name}. "
                f"Describe the arrival.{self.brevity()}")

    # ---------- phantom steed ----------

    def field_phantom_steed(self, ability, intent, text: str) -> str | None:
        S = F["phantom_steed"]
        tier = ability.tier.value
        self.player.mounts = [m for m in self.player.mounts if m["id"] != "phantom_steed"]
        self.player.mounts.append({"id": "phantom_steed", "name": "your phantom steed", "speed": tier_value(S["speed"], tier),
                                   "stamina": tier_value(S["stamina"], tier)})
        self.player.mount = "phantom_steed"
        console.note(f"Your phantom steed answers and you mount. Journeys are {round(tier_value(S['speed'], tier) * 100)}% shorter "
                     f"and {round(tier_value(S['stamina'], tier) * 100)}% less wearying. It cannot die.")
        return "A spectral steed gathers out of the air and stands ready for them to ride. Describe it."


class FieldActions(FieldActionsBase, FieldFunctions):
    pass
