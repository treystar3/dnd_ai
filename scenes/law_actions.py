"""Theft, force and the law as the world scene runs them. The dice, bars and numbers are in engine/law.py and data/rules/law.yaml.

A theft takes something that really exists - a ware on a stall, a piece of gear in stock, a story object already found on this person or
in this place - or, once per person or place, a story object the player went looking for that the model judges plausible. The model names
and describes that object; the engine owns whether it exists, what it is worth, and who sees what."""
import re

from core.models import KeyItem
from engine import regard                                   # (f480)
from engine import voice_rules
from engine import checks, clock, inventory as inv, items, law, locks, money, pools, pulse, purse, questions, standing
from engine.domain_events import BreakIn, Bribe, FinePaid, Jailed, PersonHarmed, RanFromWatch, TalkedOut, Theft
from engine.combat import RULES as COMBAT_RULES
from llm.contracts import ObjectVerdict
from llm.gateway import generate
from ui import console
from engine.names import cap_first                      # (f422) a capital first letter, the rest as written

H = law.H

PLAUSIBLE_SYSTEM = """You decide whether something a player went looking for plausibly exists on a person or in a place in a role-playing game.
Say yes to ordinary belongings of that kind of person or place (a merchant keeps a ledger and letters, a priest a prayer book,
a smith their tools, a captain a seal, a hall a strongbox of papers). Say no to the absurd or magical (a dragon egg in a baker's
pocket), to anything vague ("something valuable", "anything"), and to money, food, drink, weapons and armor.
If plausible, give it a short name (two to four words), one plain sentence describing it (nothing magical unless the place is
holy or arcane), and its worth: trinket (little), ordinary, valuable, or priceless (a relic or a great secret).
If not, say why in a few words.
If the thing would be kept locked up (a ledger in a strongbox, a relic in a locked back room), set locked true and name what is locked in
behind ("the back room", "a strongbox"). If the player is asking for a KEY, set is_key true and put what it opens in behind;
a key is plausible when the holder would keep one (a shopkeeper's key to their own back room)."""


def _words(text: str) -> set[str]:
    stop = {"the", "my", "a", "an", "some", "of", "his", "her", "their", "its", "our", "your", "from", "out", "off", "up", "and", "for", "to", "in", "take", "steal"}
    return {w.rstrip("s") for w in re.findall(r"[a-z]+", text.lower().replace("_", " ")) if len(w) > 2 and w not in stop}


class LawActions:
    # ------------------------------------------------------------------ heat bookkeeping
    def town_here(self) -> str:
        return pulse.town_of(self.world, self.player.location)

    def lawless_here(self) -> bool:
        return bool(self.world.places[self.town_here()].danger)

    def heat_here(self) -> int:
        state = self.player_of(self.acting)
        return law.current_heat(state, standing.visible_town(state, self.acting, self.town_here()), clock.day(self.minutes))

    def heat_price(self) -> float:
        return law.price_factor(self.heat_here()) * self.standing_price()

    def heat_trust(self) -> int:
        return H["first_meeting_trust"] if self.heat_here() >= H["tiers"]["cold"] else 0


    # ------------------------------------------------------------------ steal
    def watchers(self, owner) -> list:
        """Other people here who could see: not the owner, not anyone bribed to look away."""
        return [n for n in self.present if (not owner or n.id != owner.id) and n.looks_away_until <= self.minutes]

    def holder_record(self, owner):
        """(list of hidden objects, saver) for the person or place the player is going through."""
        if owner:
            return owner.hidden, lambda: self.store.save_npc(owner)
        where = self.player.location
        hidden = self.store.load_place(where).hidden

        def save():                                   # reload, so a lock changed since is not overwritten
            state = self.store.load_place(where)
            state.hidden = hidden
            self.store.save_place(state)
        return hidden, save

    def find_loot(self, owner, wanted: str, text: str) -> dict:
        """What the player is reaching for: something real if there is a match, otherwise nothing yet."""
        name = wanted or text
        offers = [o for o in self.stock_here() if not owner or o[0].id == owner.id]
        w_words = _words(name)
        best, best_hits = None, 0
        for o in offers:
            hits = len(w_words & _words(f"{items.display_name(o[1])} {o[1].good} {o[1].material} {items.base_of(o[1]).name}"))
            if hits > best_hits:
                best, best_hits = o, hits
        if best:
            npc, item, price = best
            return {"mode": "stock", "npc": npc, "item": item, "value": items.price(item), "label": item.name, "story": False}
        for n in ([owner] if owner else []) + [n for n in self.present if not owner or n.id != owner.id]:
            for w in self.wares_of(n):                                 # (f545) a held stock can be stolen from, as a ware can
                if w.kind in ("item", "material") and w.item and set(inv._plain_words(name)) & inv.ware_words(w):   # (f545's review)
                                                                                  # by the ware's own words, never the sack it is sold in
                    return {"mode": "ware", "npc": n, "ware": w, "value": w.price, "label": w.name, "story": False}
        records, save = self.holder_record(owner)
        searched = [(records, save)] + ([self.holder_record(None)] if owner else [])
        for recs, sv in searched:                     # a locked thing and its key live with the place, whoever owns them
            for rec in recs:
                if w_words & _words(rec["name"]):
                    return {"mode": "hidden", "record": rec, "save": sv, "value": law.worth_value(rec["worth"]), "label": rec["name"],
                            "story": True, "taken": rec.get("taken", False), "owner": owner}
        return {"mode": "new", "records": records, "save": save, "value": 0, "label": wanted or "something", "story": True, "owner": owner}

    def judge_object(self, owner, wanted: str, text: str) -> ObjectVerdict:
        who = (f"{owner.label(self.acting)}, a {owner.role.replace('_', ' ')}. {owner.description} {owner.activity}".strip() if owner
               else f"the place itself: {self.place.name} ({self.place.type})")
        place = f"{self.place.name} ({self.place.type})"
        return generate("plausible_object", PLAUSIBLE_SYSTEM,
                        f"HOLDER: {who}\nPLACE: {place}\nTHE PLAYER IS LOOKING FOR: {wanted or text}\nPLAYER TYPED: \"{text}\"",
                        ObjectVerdict, temperature=0.3, retries=1, max_tokens=200)

    def on_steal(self, intent, text: str) -> None:
        owner = next((n for n in self.present if n.id == intent.target), None)
        wanted = (intent.item or intent.ware or "").strip()
        loot = self.find_loot(owner, wanted, text)
        c = self.player.character
        day, turn = clock.day(self.minutes), self.store.meta.turn
        nothing = ""
        if loot["mode"] == "hidden" and loot["taken"]:
            nothing = f"{loot['label']} is already gone - the player took it earlier"
        elif loot["mode"] == "new":
            nothing = self.create_object(owner, loot, wanted, text)
        # something kept behind a lock stays out of reach until the lock is open (a key opens it at once)
        if loot["mode"] == "hidden" and not nothing and loot["record"].get("lock"):
            blocked = self.lock_blocks(loot["record"]["lock"], text)
            if blocked:
                after = dict(self.loot_sought(intent, loot), lock_id=loot["record"]["lock"], place=self.player_of(self.acting).location)
                self.failed(self.acting, intent, after=after, why="locked")
                self.narrate(blocked, text)
                return
        holder = owner.label(self.acting) if owner else f"the {self.place.name}"
        # the roll
        zone = law.zone_level(self.world, self.player.location)
        triggers = self.check_triggers("stealth", False)
        extras = sum(v for _, v in self.check_bonuses("stealth", owner, False, text))
        bonus = checks.passive_points(c, "stealth", triggers) + getattr(c, "trained", {}).get("stealth", 0) + extras
        target_pct = -sum(checks.RULES["traits"].get(t, {}).get("stealth", 0) for t in owner.traits) if owner else 0
        watchers = self.watchers(owner)
        value = loot["value"]
        res = law.attempt(zone, c.attributes.dexterity, bonus, value, owner is not None, len(watchers), target_pct,
                          checks.gear_points(c, "stealth", triggers))
        from engine import world_perks
        degree = "failure" if nothing else world_perks.gamble(c, res["degree"])
        if world_perks.bad(c, degree) and not nothing:
            from engine import public_identity
            state = self.player_of(self.acting)
            law.add_heat(state, self.town_here(), world_perks.P["all_or_nothing"]["bad_heat"], clock.day(self.minutes),
                         public_identity.visible_ref(state, self.acting))
            console.note("You fumble it, badly and loudly. People will talk about this (All or Nothing).")
        console.debug(f"steal: zone {zone}, window {res['window']}, score {res['score']:.0f}, bar {res['bar']:.0f}, "
                      f"x{res['mult']:.2f}, roll {res['roll']} -> {degree}{' (hopeless: the roll is skipped)' if res['hopeless'] else ''}")
        console.note(checks.label("Theft", degree))
        # who sees
        noticed = []
        if owner and law.notices(degree, owner.role, is_target=True):
            noticed.append(owner)
        noticed += [w for w in watchers if law.notices(degree, w.role)]
        took = (not nothing) and degree != "failure"
        if took and not self.take_loot(loot, owner, holder):
            took, nothing = False, self.STALE_OFFER
        if not took:
            self.failed(self.acting, intent, after=self.loot_sought(intent, loot), why=nothing or degree)   # (f839) not got
        self.record_theft(loot, owner, noticed, took, degree, nothing, day, turn)
        if took and loot["mode"] == "hidden" and loot["record"].get("opens"):
            self.key_taken(loot["record"]["opens"], day, bool(noticed))
        self.narrate(self.theft_event(loot, holder, degree, took, nothing, res["hopeless"], owner, noticed), text)
        self.store.save_player(self.player)

    def loot_sought(self, intent, loot: dict) -> dict:
        """(f839) What a theft was after: the step's item or ware, else the loot it chose by the line's words (never its holder);
        nothing named when it chose none."""
        if (intent.item or intent.ware or "").strip():
            return self.after_of(intent)
        return {"item": loot["label"]} if loot["mode"] != "new" and loot.get("label") else {}

    def take_loot(self, loot: dict, owner, holder: str) -> bool:
        mode = loot["mode"]
        if mode == "stock":
            item, npc = loot["item"], loot["npc"]
            if item.uid.startswith("relic_"):
                self.player.relics_bought.append(item.uid[len("relic_"):])
            else:
                item = self.store.take_merchant_stock(npc, item.uid)
                if item is None:
                    return False
            self.to_pack(item)
        elif mode == "ware":
            w = loot["ware"]
            if w.id.startswith("stock:"):                             # (f545) taken from what they hold: one fewer, and lost to them
                from engine import situation_parts
                if not situation_parts.take_stock(self.store, loot["npc"].id, w.item, 1, self.minutes, "lost"):
                    return False
            self.to_pack(items.make_raw(w.item) if w.kind == "material" else inv.make_good(w.item, 1))
        else:
            rec = loot["record"]
            rec["taken"] = True
            loot["save"]()
            self.to_keys(KeyItem(
                id=self.named_key_id(self.acting, rec["name"]), name=rec["name"], description=rec["description"],
                kind="key", source=owner.name if owner else self.place.name, day=clock.day(self.minutes), opens=rec.get("opens", "")))
            console.ledger(f"Key item taken: {rec['name']}. {rec['description']}")
        console.note(f"You take {loot['label']}.")
        return True

    def record_theft(self, loot, owner, noticed, took, degree, nothing, day, turn) -> None:
        """The world learns of it (engine/reactions.py): who saw it remembers and trusts less, the tale starts, the watch may hear."""
        self.notice(Theft(minute=self.minutes, place=self.player.location, witnesses=tuple(n.id for n in noticed),
                          npc=owner.id if owner else "", name=owner.label(self.acting) if owner else "", item=loot["label"], took=took,
                          story=bool(loot["story"]), value=int(loot["value"] or 0)), owner, *noticed)

    def theft_event(self, loot, holder, degree, took, nothing, hopeless, owner, noticed) -> str:
        what = loot["label"]
        who = ", ".join(n.label(self.acting) for n in noticed)
        if nothing:
            base = (f"The player quietly goes through {holder} looking for {what}, but {nothing}. Describe the search coming up "
                    f"empty. Do not invent anything they find. " + voice_rules.NOTHING)
        elif took:
            how = {"strong success": "smoothly and without a flicker of notice", "success": "cleanly",
                   "partial": "with a clumsy moment that could have given them away"}[degree]
            base = f"The player takes {what} from {holder}, {how}. Describe the lifting."
        else:
            base = (f"The player tries to take {what} from {holder} and cannot manage it"
                    + (" - it is far beyond their skill" if hopeless else "") + ". They come away empty-handed. "
                    f"Name only {what}: do not mention any other object, and not the player's own gear. " + voice_rules.NOTHING)
        if noticed:
            base += (f" {who} notice{'s' if len(noticed) == 1 else ''} what the player is doing and react: sharp words, alarm or"
                     f" a hard stare. Nobody draws a weapon or attacks; the game handles what comes next.")
        elif took:
            base += " Nobody notices. No one reacts."
        return base

    # ------------------------------------------------------------------ locks
    def place_state(self):
        return self.store.load_place(self.player.location)

    def lock_by_id(self, lock_id: str) -> dict | None:
        return next((l for l in self.place_state().locks if l["id"] == lock_id), None)

    def save_lock(self, lock: dict) -> None:
        state = self.place_state()
        state.locks = [lock if l["id"] == lock["id"] else l for l in state.locks]
        self.store.save_place(state)

    def lock_told(self, lock: dict) -> None:
        """(f1052) The acting character is told of this lock: a look for it is answered from it from then on (engine/sought.py)."""
        if not locks.known(lock, self.acting):
            lock["known_to"] = [*lock.get("known_to", ()), self.acting]
            self.save_lock(lock)

    def lock_for(self, behind: str, owner, worth: str) -> dict | None:
        """The lock the model named: one already here that matches, or a new one (a place keeps only a few)."""
        state = self.place_state()
        found = locks.find(state.locks, behind, owner.id if owner else "")
        if found:
            return found
        if len(state.locks) >= law.L["lock"]["max_per_place"]:
            return None
        lock = locks.make(behind, owner.id if owner else "", worth, state.locks, keeper=owner.role if owner else "")
        if spot := self.player_of(self.acting).spot:
            lock["spot"] = spot
        state.locks.append(lock)
        self.store.save_place(state)
        return lock

    def create_object(self, owner, loot: dict, wanted: str, text: str) -> str:
        """The player went looking for something that does not exist yet. Ask whether it plausibly does; if so make it (behind a lock if
        it would be kept so). Returns why nothing turned up, or '' when the object now exists (loot is updated to point at it)."""
        c = self.player.character
        asked_key = "key" in _words(wanted or text) or "key" in (wanted or text).lower()
        every = loot["records"] + (self.holder_record(None)[0] if owner else [])
        plain = [r for r in every if not r.get("opens")]
        if plain and not asked_key:
            return "there is nothing else of the kind to be found here"
        try:
            verdict = self.judge_object(owner, wanted, text)
        except Exception:
            verdict = ObjectVerdict(plausible=False, reason="nothing turns up")
        name = verdict.name.strip()
        if not (verdict.plausible and name and self.story_object(name)
                and not any(k.name.lower() == name.lower() for k in c.key_items)):
            if not verdict.plausible and verdict.reason.strip():
                console.debug(f"steal: not plausible ({verdict.reason.strip()})")   # (f839) the model's reason is the record's, never the brief's
            return "nothing of the kind is here"
        rec = {"name": name, "description": verdict.description.strip(), "worth": verdict.worth, "taken": False}
        behind = verdict.behind.strip()
        if verdict.is_key:
            lock = self.lock_for(behind or "the locked door", owner, verdict.worth)
            if not lock:
                return "nothing of the kind is here"
            if any(r.get("opens") == lock["id"] for r in every):
                return "there is nothing else of the kind to be found here"
            rec["opens"] = lock["id"]
        else:
            if plain:
                return "there is nothing else of the kind to be found here"
            if verdict.locked and behind:
                lock = self.lock_for(behind, owner, verdict.worth)
                if lock:
                    rec["lock"] = lock["id"]
        if rec.get("lock") or rec.get("opens"):
            place_recs, loot["save"] = self.holder_record(None)
            place_recs.append(rec)
        else:
            loot["records"].append(rec)
        loot.update(mode="hidden", record=rec, value=law.worth_value(rec["worth"]), label=name, taken=False)
        loot["save"]()
        return ""

    def has_key(self, lock: dict) -> bool:
        return any(k.opens == lock["id"] for k in self.player.character.key_items)

    def lock_blocks(self, lock_id: str, text: str) -> str:
        """If the lock is still shut: an event line (nothing is taken). A usable key opens it quietly and returns ''."""
        lock = self.lock_by_id(lock_id)
        if not lock or locks.is_open(lock):
            return ""
        self.lock_told(lock)
        day = clock.day(self.minutes)
        if self.has_key(lock) and locks.key_fits(lock, day):
            self.open_lock(lock, "key")
            return ""
        changed = " The key no longer fits. Someone has changed the lock." if self.has_key(lock) else ""
        console.note(f"{cap_first(lock['name'])} is locked.{changed}")
        return (f"The player reaches for what is kept in {lock['name']}, but it is locked and they cannot get at it.{changed} "
                f"Describe the closed door or lid. Do not invent anything they find; the lock must be opened first.")

    def open_lock(self, lock: dict, how: str) -> None:
        lock["state"] = "open"
        self.save_lock(lock)
        self.advance(law.L["lock"]["minutes"]["key"] if how == "key" else 0)
        if how == "key":
            console.note(f"Your key opens {lock['name']}.")

    def key_taken(self, lock_id: str, day: int, seen: bool) -> None:
        lock = self.lock_by_id(lock_id)
        if lock:
            locks.key_stolen(lock, day, seen)
            self.save_lock(lock)

    def pay_field_ability(self, fn: str):
        """The character's ability with this field function, if it is ready and they can pay for it - paid for. Else None."""
        c = self.player.character
        from engine import loadout
        ab = next((a for a in loadout.prepared(c) if a.field_use == fn), None)      # only what is brought
        if not ab or self.field_ready_in(ab):
            return None
        pool = ab.resource.value
        table = "ability_cost_percent" if pool == "mana" else "stamina_cost_percent"
        cost = pools.reference_pool(pool, c.level) * COMBAT_RULES[table][ab.tier.value] / 100
        if getattr(ab, "rank", 0):
            from engine import spells
            cost = spells.mana(ab)                      # (f397) a ranked spell's flat cost
        if pools.current(c, pool) < cost:
            console.note(f"You have no {pool} left for {ab.name}.")
            return None
        setattr(c, pool, pools.current(c, pool) - cost)
        return ab

    def pay_picklock(self) -> tuple[float, str]:
        """A picklock ability helps if the character has one and can pay for it. Returns (bonus percent of the window, its name)."""
        ab = self.pay_field_ability("picklock")
        if not ab:
            from engine import loadout
            if any(a.field_use == "picklock" for a in loadout.prepared(self.player.character)):
                console.note("You try it by hand.")
            return 0.0, ""
        return float(law.L["lock"]["picklock_bonus"][ab.tier.value]), ab.name

    def on_unlock(self, intent, text: str) -> None:
        state = self.place_state()
        owner = next((n for n in self.present if n.id == intent.target), None)
        what = (intent.item or "").strip() or text
        lock = locks.find(state.locks, what, owner.id if owner else "")
        c = self.player.character
        day, turn = clock.day(self.minutes), self.store.meta.turn
        if lock:
            self.lock_told(lock)
        if lock and locks.is_open(lock):
            self.narrate(f"The player goes to {lock['name']}; it is already open. Describe it.", text)
            return
        if not lock:
            lock = self.invent_lock(owner, what, text)
            if not lock:
                self.refuse("There is no lock here that you can find.")
                return
            self.lock_told(lock)
        L = law.L["lock"]
        lock_owner = next((n for n in self.present if n.id == lock["owner"]), None)
        if self.has_key(lock) and locks.key_fits(lock, day):
            self.open_lock(lock, "key")
            self.narrate(f"The player opens {lock['name']} with a key they carry. Describe it; nothing is found yet.", text)
            self.store.save_player(self.player)
            return
        changed = self.has_key(lock)
        # the roll
        zone = law.zone_level(self.world, self.player.location)
        triggers = self.check_triggers("stealth", False)
        extras = sum(v for _, v in self.check_bonuses("stealth", lock_owner, False, text))
        boost, tool = self.pay_picklock()
        bonus = checks.passive_points(c, "stealth", triggers) + getattr(c, "trained", {}).get("stealth", 0) + extras + boost
        watchers = self.watchers(lock_owner)
        force = self.owns("siege_breaker") and c.attributes.strength > c.attributes.dexterity
        if self.owns("siege_breaker") and tool:
            boost, tool = 0.0, ""                         # Siege Breaker needs no tools: force is the tool
        res = law.attempt(zone, c.attributes.strength if force else c.attributes.dexterity, bonus, 0, lock_owner is not None,
                          len(watchers), locks.difficulty(lock), checks.gear_points(c, "stealth", triggers))
        if self.owns("siege_breaker"):
            console.note("You put your strength to it instead of your skill (Siege Breaker).")
        from engine import world_perks
        degree = world_perks.gamble(c, res["degree"])
        console.debug(f"unlock: zone {zone}, window {res['window']}, score {res['score']:.0f}, bar {res['bar']:.0f}, "
                      f"x{res['mult']:.2f}, roll {res['roll']} -> {degree}{' (hopeless: the roll is skipped)' if res['hopeless'] else ''}")
        console.note(checks.label("Lock", degree))
        noticed = []
        if lock_owner and law.notices(degree, lock_owner.role, is_target=True):
            noticed.append(lock_owner)
        noticed += [w for w in watchers if law.notices(degree, w.role)]
        opened = degree != "failure"
        self.advance(L["minutes"][degree])
        if opened:
            lock["state"] = "open"
        else:
            locks.jam(lock)
            after = dict(self.after_of(intent), lock_id=lock["id"], place=self.player_of(self.acting).location)
            self.failed(self.acting, intent, after=after, why=degree)
        self.save_lock(lock)
        self.record_break_in(lock, lock_owner, noticed, opened, day, turn)
        self.narrate(self.unlock_event(lock, degree, opened, res["hopeless"], tool, changed, noticed), text)
        self.store.save_player(self.player)

    def invent_lock(self, owner, what: str, text: str) -> dict | None:
        """The player tries a lock nobody has mentioned. Ask whether this person or place plausibly has one; if so it exists now."""
        try:
            verdict = self.judge_object(owner, f"a locked {what}", f"{text} (is there plausibly a locked {what} here?)")
        except Exception:
            return None
        behind = verdict.behind.strip() or verdict.name.strip()
        if not (verdict.plausible and behind):
            return None
        return self.lock_for(behind, owner, verdict.worth)

    def record_break_in(self, lock, owner, noticed, opened, day, turn) -> None:
        self.notice(BreakIn(minute=self.minutes, place=self.player.location, witnesses=tuple(n.id for n in noticed),
                            npc=owner.id if owner else "", name=owner.label(self.acting) if owner else "", lock=lock["name"], opened=opened), owner, *noticed)

    def unlock_event(self, lock, degree, opened, hopeless, tool, changed, noticed) -> str:
        what = lock["name"]
        by = f" with {tool}" if tool else ""
        if opened:
            how = {"strong success": "quickly and without a sound", "success": "after a little work",
                   "partial": "but not quietly - the metal scrapes and clicks"}[degree]
            base = f"The player works {what} open{by}, {how}. Describe the lock giving way. Do not say what lies beyond."
        else:
            base = (f"The player tries {what}{by} and cannot open it" + (" - it is far beyond their skill" if hopeless else "")
                    + ". The lock holds, and it feels a little tighter than before.")
        if changed:
            base += " Their stolen key no longer fits; the lock has been changed."
        if noticed:
            who = ", ".join(n.label(self.acting) for n in noticed)
            base += (f" {who} notice{'s' if len(noticed) == 1 else ''} and react: sharp words, alarm or a hard stare. "
                     f"Nobody draws a weapon or attacks; the game handles what comes next.")
        return base

    # ------------------------------------------------------------------ force
    def after_force(self, intent, text: str) -> bool:
        """Hands laid on someone: an assault. The target always knows; others may see. (f824) Only on the one the reader named, here, and
        only when the step happened; with law.yaml's key on, only when a ruling applied to them in this step an effect the law counts.
        Judged once a step. True when they fought back."""
        from engine import operation
        op = operation.current()
        if op is not None:
            if op.settled:
                return False
            op.settled = True
        named = getattr(intent, "_named", None)               # (f824) the one the reader named, never one the game filled in
        want = intent.target if named is None else (self.settle_target(named) if named else "")
        npc = next((n for n in self.present if want and n.id == want), None)
        if npc is None or not operation.stood(op):
            return False
        if law.assault_needs_effect() and not law.assaulted(op.changed if op is not None else (), npc.id):
            return False
        seen = [w for w in self.watchers(npc) if law.notices("success", w.role, assault=True)]
        place = self.player_of(self.acting).location                   # (f824) the mover's place, by id
        self.notice(PersonHarmed(minute=self.minutes, place=place, witnesses=tuple(n.id for n in [npc] + seen), npc=npc.id, name=npc.label(self.acting)), npc, *seen)
        if law.fights_back(npc.role, npc.traits):
            console.debug(f"{npc.label(self.acting)} fights back")
            self.narrate(f"{npc.label(self.acting)} does not take it. They break free and hit back, shoving the player away and shouting for "
                         f"help. No one is killed; keep it to a scuffle of a few seconds.", text)
            if npc.role in H["guard_roles"]:
                self.arrest(npc, self.town_here(), forced=True)
            return True
        return False

    # ------------------------------------------------------------------ the law catches up
    def law_check(self) -> None:
        """After each turn: a guard who sees you while you are wanted in this town comes for you (once a day per town)."""
        if self.combat or self.lawless_here() or self.door_asked():          # (f1237) nothing is asked over a question that stands
            return
        town, day = self.town_here(), clock.day(self.minutes)
        actor = self.acting
        state = self.player_of(actor)
        for guard in self.present:
            if guard.role not in H["guard_roles"] or guard.looks_away_until > self.minutes:
                continue
            for subject, level in law.charges(state, actor, guard, town, day):
                state.confronted[standing.book_town(town, subject)] = day
                self.store.save_player(state, actor)
                args = {"subject": subject} if getattr(state, "public_persona", None) else {}
                if level == "wanted":
                    self.arrest(guard, town, **args)
                else:
                    self.law_confront(guard, town, **args)
                return

    def law_terms(self, arrested: bool, guard, fine: int) -> tuple:
        """(f1237) The watch's question as it is asked of this purse now: what fills its words, its menu, and the cases that hold."""
        me = self.player_of(self.acting)
        above, short = self.owns("above_the_law"), me.character.coins < fine
        cell, words, n = law.jail_cost(me.character.coins, fine), questions.Q["door"], H["jail_days"]
        filled = {"guard": guard.label(self.acting), "fine": money.words(fine), "days": f"{n} day{'s' if n != 1 else ''}", "jail_cost": money.words(cell)}
        filled["jail"] = words["jail" if cell else "jail_free"].format(**filled)
        when = {"arrested": arrested, "above": above and (arrested or short), "jailed": short and not above, "short": short, "stopped": not arrested,
                "stopped_short": short and not arrested}
        return filled, "confronted" if not arrested else "above" if above else "arrested", [k for k, holds in when.items() if holds]

    def ask_law(self, arrested: bool, guard, town: str, fine: int, subject: str | None = None) -> None:
        """(f460) The watch's question ends the turn. (f1237) It is answered at the answer door (scenes/answer_door.py), and each answer
        says what it will cost this purse."""
        case = {"subject": subject, "case": law.case_id(self.player_of(self.acting), town, subject)} if subject else {}
        self.ask_door("law", *self.law_terms(arrested, guard, fine), guard=guard.id, town=town, fine=fine, arrested=arrested, **case)

    def law_guard(self, asked: dict):
        """(f1237) The guard who asked, here or not; None when they are nobody any more."""
        from engine import crashlog
        who = asked["data"]["guard"]
        guard = next((n for n in self.present if n.id == who), None)
        if guard is None:
            with crashlog.carried("the guard whose question is answered, read from the save", quiet=(FileNotFoundError,)):
                guard = self.store.load_npc(who)
        return None if guard is None or guard.gone else guard

    def stands_law(self, asked: dict) -> str:
        """(f1237) A case closed since spends the line; a guard who is gone for good lets the question go, and so, unsaid, does another
        place; and when its answers would not cost this purse now what was printed, it is asked anew before any of them is taken."""
        d = asked["data"]
        if d.get("case") and d["case"] != law.case_id(self.player_of(self.acting), d["town"], d.get("subject")):
            return "spent"
        guard = self.law_guard(asked)
        if guard is None:
            return "let go"
        if d["door"]["place"] != self.player_of(self.acting).location:
            return "gone"
        now = self.door_of("law", *self.law_terms(d["arrested"], guard, d["fine"]))[1]["options"]
        if [(o["cost"], o["sure"]) for o in now] == [(o["cost"], o["sure"]) for o in d["door"]["options"]]:
            return "stands"
        self.ask_law(d["arrested"], guard, d["town"], d["fine"], d.get("subject"))
        return "asked anew"

    def settle_law(self, asked: dict, code: str, words: str) -> None:
        d = asked["data"]
        self.settle(self.law_guard(asked), d["town"], code, d["fine"], **({"subject": d["subject"]} if d.get("subject") else {}))

    def law_confront(self, guard, town: str, subject: str | None = None) -> None:
        heat = law.assessed_heat(self.player_of(self.acting), town, clock.day(self.minutes), subject)
        fine = law.fine(heat)
        self.narrate(f"{guard.label(self.acting)} steps into the player's path: word of their thieving has reached the watch. Describe the guard "
                     f"stopping them, stern, hand near a weapon but not drawing it. Do not resolve anything; the game will.", "")
        self.ask_law(False, guard, town, fine, subject)

    def arrest(self, guard, town: str, forced: bool = False, subject: str | None = None) -> None:
        state = self.player_of(self.acting)
        if subject is None and getattr(state, "public_persona", None):
            from engine import public_identity
            subject = public_identity.visible_ref(state, self.acting)
        heat = law.assessed_heat(state, town, clock.day(self.minutes), subject)
        fine = law.fine(heat)
        self.narrate(f"{guard.label(self.acting)} and the watch take hold of the player: they are wanted here. Describe the arrest. "
                     f"Do not resolve anything; the game will.", "")      # (f413) no length (f375)
        self.ask_law(True, guard, town, fine, subject)

    def settle(self, guard, town: str, pick: str, fine: int, subject: str | None = None) -> None:
        c, day = self.player_of(self.acting).character, clock.day(self.minutes)
        seen = (guard.id,)
        if pick == "pay":
            if c.coins >= fine:
                purse.move(c, -fine, "fine", to=guard.id,              # (f804) one purse: the passage names no amount
                           say=f"The player has paid {guard.label(self.acting)} the watch's fine, {money.words(fine)}; it is settled.")
                law.close_case(self.player_of(self.acting), town, day, subject)
                self.notice(FinePaid(minute=self.minutes, place=self.player.location, witnesses=seen, npc=guard.id, name=guard.label(self.acting), amount=fine), guard)
                console.note(f"You pay {money.fmt(fine)}. Purse: {money.fmt(c.coins)}")
                self.narrate(f"The player pays {guard.label(self.acting)} the fine. The guard counts it and lets them go with a warning.", "")
            else:
                console.note("You cannot cover the fine.")
                self.serve_time(guard, town, fine, subject)
        elif pick == "jail":
            self.serve_time(guard, town, fine, subject)
        elif pick == "talk":
            degree = self.resolve("persuasion", guard, talking=True)
            relief = H["talk_relief"].get(degree, 0)
            if relief:
                law.relieve(self.player_of(self.acting), town, day, subject, relief)
                self.notice(TalkedOut(minute=self.minutes, place=self.player.location, witnesses=seen, npc=guard.id, name=guard.label(self.acting)), guard)
                self.narrate(f"The player talks {guard.label(self.acting)} down. The guard relents with a warning. Keep it short.", "")
            elif degree == "partial":
                console.note("The guard isn't swayed and still wants the fine.")
                self.settle(guard, town, "pay", fine, subject)
            else:
                console.note("The guard won't hear it. You're under arrest.")
                self.arrest(guard, town, forced=True, subject=subject)
        elif pick == "bribe":
            self.settle_bribe(guard, town, fine, subject)
        else:
            self.notice(RanFromWatch(minute=self.minutes, place=self.player.location, witnesses=seen, npc=guard.id, name=guard.label(self.acting)), guard)
            self.narrate(f"The player bolts from {guard.label(self.acting)} and slips away through the crowd.", "")
        self.store.save_npc(guard)
        self.store.save_player(self.player_of(self.acting))

    def settle_bribe(self, guard, town: str, fine: int, subject: str | None = None) -> None:
        c, day = self.player_of(self.acting).character, clock.day(self.minutes)
        if c.coins < fine:
            console.note("You cannot cover that.")
            return self.arrest(guard, town, forced=True, subject=subject)
        B = checks.RULES["bribe"]
        wealth = B["wealth"].get(guard.role, B["default_wealth"])
        pct = fine / wealth * 100
        bonus = max(B["floor"], min(B["cap"], B["per_percent"] * (pct - B["break_even"])))
        degree = self.resolve("persuasion", guard, talking=True, extra=[(f"offer is {pct:.0f}% of their wealth", bonus)])
        if degree in ("strong success", "success"):
            purse.move(c, -fine, "bribe", to=guard.id,                 # (f804) one purse: "some coin" in the passage
                       say=f"The player has paid {guard.label(self.acting)} {money.words(fine)} to forget what they knew, and they took it; "
                           "it is settled.")
            law.relieve(self.player_of(self.acting), town, day, subject, H["bribe_relief"])
            guard.looks_away_until = self.minutes + law.N["look_away_minutes"]
            self.notice(Bribe(minute=self.minutes, place=self.player.location, witnesses=(guard.id,), npc=guard.id, name=guard.label(self.acting), amount=fine,
                              worked=True, degree=degree, favor="forget what they knew", confrontation=True, guard=True), guard)
            console.ledger(f"The coins vanish. Purse: {money.fmt(c.coins)}")
            self.narrate(f"The player slips {guard.label(self.acting)} some coin. The guard pockets it and turns away.", "")
        else:
            regard.step(guard, self.acting, B["trust"][degree], cause="bribed", minute=self.minutes)   # (f480)
            self.notice(Bribe(minute=self.minutes, place=self.player.location, witnesses=(guard.id,), npc=guard.id, name=guard.label(self.acting), amount=fine,
                              worked=False, degree=degree, favor="forget what they knew", confrontation=True, guard=True), guard)
            console.note("The guard refuses the bribe. You're under arrest.")
            self.arrest(guard, town, forced=True, subject=subject)

    def serve_time(self, guard, town: str, fine: int, subject: str | None = None) -> None:
        me = self.player_of(self.acting)
        c = me.character
        if self.owns("above_the_law"):
            return self.pay_in_standing(guard, town, fine, subject)
        price = law.jail_cost(c.coins, fine)
        if price:                                                        # (f804) one purse: the stay's passage tells no coin
            purse.move(c, -price, "bail", to=guard.id,
                       say=f"The player has paid {money.words(price)} to the watch on their release from the cells; it is settled.")
        self.advance(H["jail_days"] * 1440)
        law.close_case(me, town, clock.day(self.minutes), subject)
        self.notice(Jailed(minute=self.minutes, place=me.location, witnesses=(guard.id,), npc=guard.id, name=guard.label(self.acting), days=H["jail_days"]), guard)
        console.note(f"You serve {H['jail_days']} days and pay {money.fmt(price)}. Purse: {money.fmt(c.coins)}")
        self.narrate(f"The player spends {H['jail_days']} days in the town cells and is released with a stern warning. "
                     f"Describe the stay.", "")

    def pay_in_standing(self, guard, town: str, fine: int, subject: str | None = None) -> None:
        """Above the Law: no cell, ever. The purse pays what it can; the rest comes off the player's name in this town."""
        from engine import pulse, world_perks
        c, day = self.player_of(self.acting).character, clock.day(self.minutes)
        paid = min(c.coins, fine)
        if paid:                                                         # (f804) one purse: "what coin they have", no amount
            purse.move(c, -paid, "fine", to=guard.id,
                       say=f"The player has paid {guard.label(self.acting)} {money.words(paid)} toward the watch's fine of "
                           f"{money.words(fine)}" + (f"; that much was settled; the rest went unpaid and came off their name in "
                                                     f"{self.world.places[pulse.town_of(self.world, town)].name}." if paid < fine else "; it is settled."))
        owed = fine - paid
        lost = round(owed / 10000 * world_perks.P["above_the_law"]["standing_per_gold"]) if owed else 0
        if lost:
            self.reputation_add(pulse.town_of(self.world, town), -lost, spread=False, subject=subject)
        law.close_case(self.player_of(self.acting), town, day, subject)
        self.notice(Jailed(minute=self.minutes, place=self.player.location, witnesses=(guard.id,), npc=guard.id, name=guard.label(self.acting), walked=True), guard)
        console.note(f"No cell for you. You pay {money.fmt(paid)}" + (f". The rest ({money.fmt(owed)}) comes out of your standing here ({-lost})" if owed else "")
                     + f". Purse: {money.fmt(c.coins)} (Above the Law)")
        self.narrate(f"The watch cannot hold the player: their kind are fined, not jailed. {guard.label(self.acting)} takes what coin they have"
                     + (" and makes sure the whole street knows the rest went unpaid" if owed else "") + ".", "")
