"""How the world learns what the player did (f330): the subscribers to the deeds the scenes publish.

Every deed of the player's that the world could notice is published once, as a typed event (engine/domain_events.py, the Deed family),
by the scene that saw it happen. This module subscribes what the world does about it, from the entry for its kind in
data/rules/reactions.yaml: who remembers it and how hard (and what it costs them in trust), what it does to standing, reputation and
heat, which companions have a view on it, and whether it goes into the deeds ledger that ends events (engine/deeds.py, run through
events.after_deed). The words people remember are the event's own (its victim's line, its witnesses' line): only the event knows what
it was. What a deed does is data; a new way for the world to notice something is a line in the table and one publish() call.

Bound to the scene (register(ws)). People are reached through ws.npc_by_id, which hands back the scene's own held copy of anyone standing
here: the scene saves those at the end of the turn, and a second copy loaded from the store would be overwritten by that save. Hires are
reached through ws.player.party. The adapters validate and skip (a kind with no entry, a town that is no place, a deed in a lawless place,
a person who is gone) and never swallow: a bug in a reaction stops the turn, as the bus promises. Tools that run without a scene publish
into silence; nothing is registered there."""
from __future__ import annotations

from pathlib import Path

import yaml
from core import yamlio

from engine import domain_events as de
from ui import console

R = yamlio.safe_load((Path(__file__).resolve().parent.parent / "data" / "rules" / "reactions.yaml").read_text(encoding="utf-8"))
KINDS: dict[str, dict] = {k: (v or {}) for k, v in R["kinds"].items()}
def _after() -> tuple:
    from engine import events
    return tuple(events.E["judge"]["relevant_deeds"])


AFTER_DEED = _after()                                              # (f597) the deeds that can move a situation: events.yaml's one list

def register(ws) -> None:
    """Subscribe once per campaign. Resolve the scene when an event is published."""
    session = ws.session
    rx = getattr(session, "reactions", None)
    if rx is None:
        rx = session.reactions = Reactions(session)
    bus = session.bus
    offs = [bus.subscribe(de.Deed, fn) for fn in (rx.ledger, rx.memories, rx.standing, rx.reputation, rx.heat, rx.hires)]
    offs.append(bus.subscribe(de.MemberDied, rx.fallen))          # (f392) the registry keeps who travelled with the player, and who fell
    offs.append(bus.subscribe(de.MemberLeft, rx.departed))
    offs.append(bus.subscribe(de.Deed, rx.first_note))
    offs.append(bus.subscribe(de.HeardAgain, rx.heard_again))     # (f1021) ...and by who hears it said again
    offs.append(bus.subscribe(de.StateChanged, rx.left_standing))  # (f1004) what an act leaves, kept by who saw it
    session.reaction_offs = offs


def rule(kind: str) -> dict:
    return KINDS.get(kind) or {}


def _flagged(table, e) -> list:
    """A table's values whose flag (an attribute of the event) holds: {inn: inn, late: sleep_late} on a Rested deed."""
    if isinstance(table, str):
        return [table]
    return [v for flag, v in (table or {}).items() if getattr(e, flag, False)]


class Reactions:
    def __init__(self, session):
        self.session = session

    @property
    def ws(self):
        return self.session.acting_scene()

    def first_note(self, e):
        from engine import notes
        notes.at_deed(self.ws, e)

    # ---- (f392) the party's lifecycle, in the registry

    def _hire_entity(self, member_id: str):
        """The registry's record of this hire, made now from their party row if there is none yet."""
        from engine import entities, party
        ws = self.ws
        ref = f"hire:{member_id}"
        e = ws.store.load_entity(ref)
        if e is not None:
            return e
        m = next((x for x in ws.player.party if str(x.get("id")) == str(member_id)), None)
        if m is None or m.get("story"):
            return None
        return entities.begin(ws.store, "hire", ref, m["name"], ws.minutes, pronoun=party.pronoun_of(m, ws.store.meta.seed, ws.player.party_used),
                              people=m.get("people", ""), owner=ws.acting, data={"role": m.get("role", ""), "note": f"a hired {m.get('role', 'companion')}"})

    def fallen(self, e) -> None:
        """A companion who dies is kept: who they were, where and how they fell. The party row is deleted when they are buried; a night's
        run had two companions die and never be spoken of again, because nothing remembered them."""
        from engine import entities
        ent = self._hire_entity(e.member_id)
        if ent is None or entities.final(ent):
            return
        ent.data.update(how=e.text(), place=self.ws.player.location, place_name=self.ws.place.name if self.ws.place else "",
                        note=f"a hired {ent.data.get('role', 'companion')} who fell travelling with the player",
                        knew=sorted(str(m["id"]) for m in self.ws.player.party if m.get("id") and str(m["id"]) != str(e.member_id)
                                    and not m.get("story")))   # (f488, S4) who travelled with them: only they grieve them
        entities.move(self.ws.store, ent, "dead", e.minute or self.ws.minutes, e.text())
        self.ws.line_losses = getattr(self.ws, "line_losses", 0) + 1     # (f583) a death this line: the grief pool
        self._let_go(e.member_id, "hire_died")

    def departed(self, e) -> None:
        from engine import entities
        ent = self._hire_entity(e.member_id)
        if ent is not None and not entities.final(ent):
            entities.move(self.ws.store, ent, "departed", e.minute or self.ws.minutes, e.text())
        self._let_go(e.member_id, "hire_left")

    def _let_go(self, member_id: str, cause: str) -> None:
        """(f481) What a hire had promised or owed is let go when they die or leave, each for that reason."""
        from engine import canon, clock
        m = next((x for x in self.ws.player.party if x.get("id") == member_id), None)
        if m is not None:
            canon.release_commitments(m, cause, clock.day(self.ws.minutes))

    # ---- where and when

    def town(self, e: de.Deed) -> str:
        from engine import pulse
        return pulse.town_of(self.ws.world, e.place or self.ws.player.location)

    def lawless(self, e: de.Deed) -> bool:
        """No law and no standing here: the scene's own rule for where the player stands (scenes/law_actions.py), the map's for elsewhere."""
        if not e.place or e.place == self.ws.player.location:
            return bool(self.ws.lawless_here())
        town = self.town(e)
        return town not in self.ws.world.places or bool(self.ws.world.places[town].danger)

    def day(self, e: de.Deed) -> int:
        from engine import clock
        return clock.day(e.minute)

    def people(self, ids) -> list:
        return [n for n in (self.ws.npc_by_id(i) for i in ids) if n is not None and not n.gone]

    # ---- the deeds ledger: what can end an event

    def ledger(self, e: de.Deed) -> None:
        if not rule(e.kind).get("ledger"):
            return
        row = e.ledger_row()
        if not row:
            return
        from engine import deeds, events
        row = dict(row)
        actor_id = e.actor or self.ws.acting
        row.setdefault("by", actor_id)
        state = self.ws.player_of(actor_id)
        if state.public_persona:
            from engine import public_identity
            row["public_subject"] = public_identity.visible_ref(state, actor_id)
        deed = deeds.log(self.ws.store, row.pop("kind"), e.minute, e.place or self.ws.player.location, **row)
        if deed["kind"] in AFTER_DEED:
            events.after_deed(self.ws, deed)              # (f597) a situation's ruling, asked outside the transaction (budget.yaml)

    # ---- who remembers

    def memories(self, e: de.Deed) -> None:
        m = rule(e.kind).get("memory")
        if not m:
            return
        day, turn = self.day(e), self.ws.store.meta.turn
        about = f"deed:{e.kind}:{getattr(e, 'item', '') or getattr(e, 'lock', '') or e.target or ''}"[:80]   # (f478) the same deed again counts up
        actor_id = e.actor or self.ws.acting
        state = self.ws.player_of(actor_id)
        from engine import public_identity
        subject = public_identity.visible_ref(state, actor_id)
        for nid in sorted(e.witnesses):
            role = "victim" if nid == e.target else "witness"
            spec = m.get(role)
            if not spec:
                continue
            line = e.victim_line() if role == "victim" else e.witness_line()
            if line:                                          # (f478) the one it was done to lived it; the others saw it, of the one who did it
                self.remember(nid, line, spec, day, turn, kind="experienced" if role == "victim" else "witnessed", subject=subject, about=about,
                              minute=e.minute, toward=subject)
        if e.target and e.target not in e.witnesses and m.get("unseen_victim"):
            line = e.unseen_line()
            if line:                                          # (f478) found afterwards, not knowing who: about no one
                self.remember(e.target, line, m["unseen_victim"], day, turn, kind="noticed", subject="", about=about, minute=e.minute,
                              toward=e.actor)

    def left_standing(self, e: de.StateChanged) -> None:
        """(f1004) A fact begins to stand: each person who saw it made keeps one row of it."""
        from engine import lasting
        if e.of == "fact" and not e.was and e.now == "standing" and (fact := lasting.standing(self.ws.store, e.ref)) is not None:
            self.saw(fact, fact.data["seen"], e)

    def heard_again(self, e: de.HeardAgain) -> None:
        from engine import lasting
        self.saw(lasting.standing(self.ws.store, e.ref), e.heard, e)

    def saw(self, fact, ids, e: de.Event) -> None:
        """What these people remember of a fact they saw made or heard said: lived by the one it is on, seen by the rest."""
        if not ids:
            return
        from engine import clock, lasting, public_identity
        subject = public_identity.visible_ref(self.ws.player_of(fact.owner), fact.owner)
        for nid in sorted(ids):
            self.remember(nid, lasting.memory_of(fact, nid), {"importance": lasting.L["seen_weight"]}, clock.day(e.minute), self.ws.store.meta.turn,
                          kind="experienced" if fact.links["on"] == f"npc:{nid}" else "witnessed", subject=subject,
                          about=lasting.memory_key(fact.ref), minute=e.minute)

    def remember(self, nid: str, text: str, spec: dict, day: int, turn: int, kind: str = "experienced", subject: str = "",
                 about: str = "", minute: int = -1, toward: str = "") -> None:
        from engine import memory
        n = self.ws.npc_by_id(nid)
        if n is None or n.gone:
            return
        memory.keep(n, text, day=day, turn=turn, kind=kind, subject=subject, importance=int(spec.get("importance", 1)), about=about, minute=minute)
        if spec.get("trust") and toward:                     # (f480) their trust in the one who did it, with the deed as its cause
            from engine import regard
            regard.step(n, toward, int(spec["trust"]), cause="deed", about=about, minute=minute)
        self.ws.store.save_npc(n)

    # ---- standing: the tale starts on its way

    def standing(self, e: de.Deed) -> None:
        s = rule(e.kind).get("standing")
        if not s:
            return
        if s.get("only") and not getattr(e, s["only"], False):
            return
        from engine import standing as st
        kind = s["kind"]
        if kind not in st.DEEDS or self.lawless(e):
            return
        weight = self.weight(s.get("weight"), e)
        if weight <= 0:
            return
        from engine import clock
        ws = self.ws
        place = ws.world.places.get(e.place or ws.player.location)
        actor_id = e.actor or ws.acting
        state = ws.player_of(actor_id)
        entry = st.report(ws.store, ws.world, state, kind, self.town(e), place.name if place else "", None,
                          e.minute, clock.day(e.minute), self.people(e.witnesses), e.item_label(), weight, seed=ws.store.meta.seed, actor_id=actor_id)
        if entry:
            console.debug(f"standing: {kind} in {self.town(e)} -> {st.standings(ws.player, self.town(e), clock.day(e.minute))}"
                          f"{' (told twisted)' if entry['deed']['twisted'] else ''}")

    def weight(self, how, e: de.Deed) -> float:
        if how == "story_or_valuable":
            from engine import law
            return 1.5 if getattr(e, "story", False) or getattr(e, "value", 0) > law.H["valuable_over"] else 1.0
        if how == "event":
            return float(getattr(e, "weight", 0.0))
        return 1.0

    # ---- reputation: the town's regard

    def reputation(self, e: de.Deed) -> None:
        r = rule(e.kind).get("reputation")
        for key in _flagged(r, e):
            self.ws.reputation_change(key, e.place or None)

    # ---- heat: how wanted it makes them

    def heat(self, e: de.Deed) -> None:
        h = rule(e.kind).get("heat")
        if not h or self.lawless(e):
            return
        from engine import law
        H = law.H
        gain = 0.0
        if "event" in h:
            gain = float(getattr(e, "heat", 0.0))
        elif not e.witnesses:
            return                                        # nobody saw: the watch never hears of it
        else:
            people = self.people(e.witnesses)
            victim = any(n.id == e.target for n in people)
            guard = any(n.role in H["guard_roles"] for n in people)
            if "offense" in h:
                gain = law.offense_heat(h["offense"], getattr(e, "value", 0), getattr(e, "story", False), only_passersby=not (victim or guard))
            elif "gain" in h:
                gain = H["gain"][h["gain"]] * (H["passerby_share"] if not (victim or guard) else 1)
        if not gain:
            return
        from engine import public_identity
        actor_id = e.actor or self.ws.acting
        state = self.ws.player_of(actor_id)
        heat = law.add_heat(state, self.town(e), gain, self.day(e), public_identity.visible_ref(state, actor_id))
        console.debug(f"offense: {e.kind}, heat +{gain:.0f} -> {heat} in {self.town(e)}")

    # ---- the companions' view

    def hires(self, e: de.Deed) -> None:
        for deed in _flagged(rule(e.kind).get("hire"), e):
            self.ws.deed(deed)


# ---------- checks

MEMORY_ROLES = ("victim", "witness", "unseen_victim")
HEAT_KEYS = ("event", "offense", "gain")
WEIGHTS = ("story_or_valuable", "event")


def problems(deed_kinds=(), quirk_deeds=(), standing_kinds=(), reputation_keys=(), heat_gains=(), offenses=()) -> list[str]:
    """What is wrong with data/rules/reactions.yaml against the tables it points into: a kind no deed declares, a memory role that is not
    one, a standing or reputation or hire or heat name the other tables do not have. Run by engine/data_check.py at start-up, so a new
    reaction is one line in the table and a typo in it is caught before play."""
    bad = []
    for kind, r in KINDS.items():
        where = f"reactions.yaml {kind}"
        if deed_kinds and kind not in deed_kinds:
            bad.append(f"{where}: no deed of that kind is declared in engine/domain_events.py")
        m = r.get("memory") or {}
        for role, spec in m.items():
            if role not in MEMORY_ROLES:
                bad.append(f"{where} memory: '{role}' is not victim, witness or unseen_victim")
            elif not isinstance(spec, dict) or not 1 <= int(spec.get("importance", 1)) <= 3:
                bad.append(f"{where} memory {role}: needs importance 1 to 3")
        st = r.get("standing")
        if st:
            if not isinstance(st, dict) or "kind" not in st:
                bad.append(f"{where} standing: needs kind")
            else:
                if standing_kinds and st["kind"] not in standing_kinds:
                    bad.append(f"{where} standing: '{st['kind']}' is not a deed in standing.yaml")
                if st.get("weight") not in (None, *WEIGHTS):
                    bad.append(f"{where} standing: weight must be one of {', '.join(WEIGHTS)}")
        rep = r.get("reputation")
        for key in ([rep] if isinstance(rep, str) else list((rep or {}).values())):
            if reputation_keys and key not in reputation_keys:
                bad.append(f"{where} reputation: '{key}' is not in pulse.yaml reputation")
        h = r.get("heat") or {}
        for k, v in h.items():
            if k not in HEAT_KEYS:
                bad.append(f"{where} heat: '{k}' is not event, offense or gain")
            elif k == "gain" and heat_gains and v not in heat_gains:
                bad.append(f"{where} heat: gain '{v}' is not in law.yaml")
            elif k == "offense" and offenses and v not in offenses:
                bad.append(f"{where} heat: offense '{v}' is not in law.yaml")
        hire = r.get("hire")
        for deed in ([hire] if isinstance(hire, str) else list((hire or {}).values())):
            if quirk_deeds and deed not in quirk_deeds:
                bad.append(f"{where} hire: '{deed}' is not a deed in quirks.yaml")
        if "ledger" in r and not isinstance(r["ledger"], bool):
            bad.append(f"{where}: ledger is true or false")
    return bad
