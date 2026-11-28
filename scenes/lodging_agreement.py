"""The accepted terms, witnessed work and room service of a lodging agreement."""
from __future__ import annotations

import config
from engine import clock, inventory, obligations, operation, regard
from scenes import trade_narration, work_barter
from scenes.work_actions import W
from ui import console


OFFER = "agreement_offer"
ACTIVE = "agreement"


def _writing(ws, actor):
    op = operation.current()
    return (config.LODGING_AGREEMENTS and actor == ws.acting and op and op.actor == actor
            and op.kind.startswith(("action:", "command:", "act:")))


def _rows(store, actor, state=("offered", "active")):
    return [row for row in store.find_entities(owner=actor, state=state)
            if row.data.get("family") in (OFFER, ACTIVE) and row.data.get("terms", {}).get("schema") == 1]


def _host(ws, actor, issuer):
    if not config.LODGING_AGREEMENTS or actor != ws.acting or not any(n.id == issuer for n in ws.present):
        return None, None
    npc = ws.store.load_npc(issuer) if ws.store.npc_exists(issuer) else None
    if not npc or npc.gone or npc.away_until > ws.minutes or npc.location != ws.player_of(actor).location:
        return None, None
    rooms = [ware for ware in ws.wares_of(npc) if ware.kind == "room"]
    return (npc, rooms[0]) if len(rooms) == 1 else (None, None)


def _can_work(ws, npc, minutes):
    from engine import routines
    if not work_barter.can_finish(ws, npc, minutes):
        return False
    _, cast = ws.streets_now()
    if cast.get(npc.id) in ws.world.places:
        return cast[npc.id] == npc.location
    habit = routines.routine_for(ws.world, ws.store.meta.seed, npc)
    if not habit or habit["place"] == npc.location:
        return True
    elapsed = work_barter.duration(ws, minutes)
    return clock.period(ws.minutes) != habit["when"] and elapsed <= clock.minutes_until(ws.minutes, habit["when"])


def opportunity(ws, actor, issuer):
    npc, ware = _host(ws, actor, issuer)
    if npc is None:
        return None
    guest = ws.player_of(actor)
    minutes = max(W["min_minutes"], round(ws.quote_ware(npc, ware).price * 60 / W["wage_per_hour"]))
    room_available = not (guest.room and guest.room_until > ws.minutes)
    hours = ws.world.roles[npc.role].hours
    return {"room": ware.id, "reward_name": ware.name, "minutes": minutes, "duration": work_barter.duration(ws, minutes),
            "shift_end": ws.minutes + clock.minutes_until_hour(ws.minutes, hours[1] % 24),
            "shift_available": bool(room_available and minutes <= W["max_minutes"] and _can_work(ws, npc, minutes)),
            "room_available": room_available}


def candidates(ws, actor):
    if not config.LODGING_AGREEMENTS or actor != ws.acting:
        return []
    people = {n.id: n for n in ws.present if not n.gone}
    out = []
    for row in _rows(ws.store, actor):
        t = row.data["terms"]
        npc = people.get(t["issuer"])
        if not npc or t["place"] != ws.player_of(actor).location:
            continue
        obj = t["objective"]
        out.append({"ref": row.ref, "version": t["version"], "state": row.state, "issuer": npc.id,
                    "issuer_name": npc.label(actor), "task": t["task"], "performance": t["performance"],
                    "object_ref": obj.get("target_ref", ""), "incarnation": obj.get("incarnation", 0),
                    "object_name": obj.get("name", ""), "duration": t["duration"], "shift_end": t["shift_end"],
                    "start_now": t["start_now"], "reward_name": t["reward_name"]})
    return out


def _exact(ws, actor, issuer, ref, version):
    row = ws.store.load_entity(ref) if ref else None
    if not row or row.owner != actor or row.state not in ("offered", "active") or obligations.holder_of(row) != issuer:
        return None
    t = row.data.get("terms") or {}
    if (row.data.get("family") != (OFFER if row.state == "offered" else ACTIVE) or t.get("schema") != 1
            or t.get("version") != version or t.get("actor") != actor or t.get("issuer") != issuer
            or t.get("place") != ws.player_of(actor).location):
        return None
    return row


def _stale(ws):
    console.note(ws.STALE_OFFER)


def _receipt(ws, line):
    # (c154) Only a bargain's material receipt displaces the worker's previous page.
    console.note(line)
    ws.remember_receipt({"type": "note", "text": console.as_shown("note", line)})


def _details(ws, actor, npc, row, *, inspection=False):
    t = row.data["terms"]
    if row.state == "offered" and t["performance"] == "shift":
        public = work_barter.terms_line(ws, npc, t)
        if inspection:
            console.note(public)
        else:
            work_barter.show(ws, npc, t["reward_name"], "work_offer", public, keep_receipt=True)
        return
    line = _job_line(row, npc.label(actor))
    if inspection:
        console.note(line)
    else:
        _receipt(ws, line)


def _job_line(row, issuer_name):
    t = row.data["terms"]
    label = "Request taken" if row.state == "active" else "Request offered"
    details = [t["task"], t["reward_name"]]
    if t["duration"]:
        details.insert(1, clock.describe_duration(t["duration"]))
    return f"{label}: " + " · ".join(details) + f" (for {issuer_name})."


def journal(ws, actor):
    # (c154) A worker can consult their own terms away from the issuer.
    lines = []
    for row in _rows(ws.store, actor):
        issuer = row.data["terms"]["issuer"]
        if ws.store.npc_exists(issuer):
            lines.append(_job_line(row, ws.store.load_npc(issuer).label(actor)))
    return lines


def _end(store, row, cause, minute):
    terminal = "withdrawn" if row.state == "offered" else "released"
    return obligations.close(store, row, terminal, cause, minute, remember=False)


def quote(ws, actor, issuer, task, *, target_ref="", start_now=False, previous_ref="", previous_version=0,
          observed_revision=None, observed_incarnation=None):
    """Admit only a prepared, supported proposal presented to this worker by this host."""
    if not _writing(ws, actor):
        return None
    npc, ware = _host(ws, actor, issuer)
    available = opportunity(ws, actor, issuer)
    task = " ".join(task.split())
    if not (available and available["room_available"] and task and (target_ref or available["shift_available"])) or (target_ref and start_now):
        _stale(ws)
        return None
    previous = _exact(ws, actor, issuer, previous_ref, previous_version) if previous_ref else None
    if previous_ref and (not previous or previous.state != "offered"):
        _stale(ws)
        return None
    rows = _rows(ws.store, actor, "offered")
    for row in rows:
        t = row.data["terms"]
        if (not previous_ref and t["issuer"] == issuer and t["place"] == npc.location and t["task"] == task
                and t["objective"].get("target_ref", "") == target_ref and t["start_now"] == bool(start_now)
                and (target_ref or t["shift_end"] == available["shift_end"])):
            previous = row
            break
    if previous is None and len(rows) >= obligations.family(OFFER)["open_cap"]:
        _stale(ws)
        return None
    objective = {}
    if target_ref:
        from engine import object_work
        objective = object_work.bind(ws, actor, target_ref, observed_revision=observed_revision,
                                     observed_incarnation=observed_incarnation)
        if not objective:
            _stale(ws)
            return None
    if previous and not previous_ref and previous.data["terms"]["objective"] == objective:
        _details(ws, actor, npc, previous)
        return previous
    version = previous.data["terms"]["version"] + 1 if previous else 1
    terms = {"schema": 1, "version": version, "actor": actor, "issuer": issuer, "payer": issuer,
             "performer": actor, "place": npc.location, "task": task, "objective": objective,
             "performance": "mend" if target_ref else "shift", "reward": ware.id, "reward_name": ware.name,
             "checkout_policy": "room_service", "collection": "on_approved_work", "start_now": bool(start_now),
             "start": "now" if start_now else "during_shift", "minutes": 0 if target_ref else available["minutes"],
             "duration": 0 if target_ref else available["duration"], "shift_end": 0 if target_ref else available["shift_end"]}
    if previous:
        _end(ws.store, previous, "replaced", ws.minutes)
    row = obligations.open_(ws.store, OFFER, issuer, actor, task, ws.minutes, terms)
    row.data["terms"]["offer_ref"] = row.ref
    row.data["key"] = row.ref
    ws.store.save_entity(row)
    _details(ws, actor, npc, row)
    return row


def _preflight(ws, actor, row, npc, ware):
    t = row.data["terms"]
    if not npc or not ware or t["reward"] != ware.id:
        return "issuer_unavailable"
    guest = ws.player_of(actor)
    if guest.room and guest.room_until > ws.minutes:
        return "already_booked"
    if t["performance"] == "mend":
        from engine import object_work
        return "" if object_work.eligible(ws, actor, t["objective"]) else "object_changed"
    if (ws.minutes + t["duration"] > t["shift_end"] or not _can_work(ws, npc, t["minutes"])
            or work_barter.duration(ws, t["minutes"]) != t["duration"]):
        return "day_over"
    return ""


def decide(ws, actor, issuer, ref, version, purpose):
    if not _writing(ws, actor):
        return None
    row = _exact(ws, actor, issuer, ref, version)
    npc, ware = _host(ws, actor, issuer)
    if not row or not npc:
        _stale(ws)
        return None
    t = row.data["terms"]
    if purpose == "decline" and row.state == "offered":
        obligations.close(ws.store, row, "released", "refused", ws.minutes, remember=False)
        _receipt(ws, work_barter.RECEIPTS["declined"].format(seller=npc.label(actor), reward=t["reward_name"]))
        return row
    if purpose == "inspect":
        if _preflight(ws, actor, row, npc, ware):
            _stale(ws)
            return None
        _details(ws, actor, npc, row, inspection=True)
        return row
    choosing = purpose in ("accept", "accept_perform") and row.state == "offered"
    performing = purpose == "perform" and row.state == "active"
    if not choosing and not performing:
        _stale(ws)
        return None
    cause = _preflight(ws, actor, row, npc, ware)
    if cause:
        _end(ws.store, row, cause, ws.minutes)
        if cause == "already_booked" and ws.player_of(actor).room == t["place"]:
            room_info(ws, actor, issuer)
        else:
            _stale(ws)
        return None
    if performing and t["performance"] == "mend":
        return row
    if choosing:
        active = _rows(ws.store, actor, "active")
        if (len(active) >= obligations.family(ACTIVE)["open_cap"] or t["objective"] and any(
                r.data["terms"]["objective"] == t["objective"] for r in active)):
            _stale(ws)
            return None
        obligations.close(ws.store, row, "taken", "agreed", ws.minutes, remember=False)
        row = obligations.open_(ws.store, ACTIVE, issuer, actor, t["task"], ws.minutes, t, key=ref)
        if t["performance"] == "mend" or not (purpose == "accept_perform" or t["start_now"]):
            _details(ws, actor, npc, row)
            return row
    elapsed = work_barter.perform_shift(ws, actor, t["minutes"])
    return _reward(ws, actor, ws.store.load_npc(issuer), ware, row, elapsed=elapsed)


def _reward(ws, actor, npc, ware, row, *, elapsed=0, evidence=None):
    t = row.data["terms"]
    guest = ws.player_of(actor)
    ws.fulfill_ware(actor, npc, ware, 1, 1)
    regard.step(npc, actor, W["trust_on_finish"], cause="work done", minute=ws.minutes)
    row.data["settlement"] = {"operation": operation.current().id, "room": guest.room, "room_until": guest.room_until}
    if evidence:
        from dataclasses import asdict
        row.data["settlement"]["evidence"] = asdict(evidence)
    obligations.close(ws.store, row, "fulfilled", "done", ws.minutes, remember=False)
    ws.notice(work_barter.WorkPaidInKind(minute=ws.minutes, place=guest.location, witnesses=(npc.id,), npc=npc.id,
                                        name=npc.label(actor), task=t["task"], reward=ware.name), npc)
    ws.store.save_npc(npc)
    receipt = work_barter.RECEIPTS["completed"].format(duration=clock.describe_duration(elapsed), seller=npc.label(actor),
                                                       task=t["task"], reward=ware.name) if elapsed else ""
    work_barter.show(ws, npc, ware.name, "work_done", receipt, room_until=guest.room_until, keep_receipt=True)
    return row


def settle_object(ws, evidence):
    from engine import object_work
    actor = evidence.actor
    if (not _writing(ws, actor) or not object_work.applied(evidence) or operation.current().id != evidence.operation
            or ws.player_of(actor).location != evidence.place):
        return None
    target = ws.store.load_entity(evidence.target_ref)
    if not (target and target.kind == "object" and target.place == evidence.place and target.state == evidence.after
            and target.data.get("incarnation") == evidence.incarnation):
        return None
    rows = ws.store.agreements_on_object(evidence.target_ref, evidence.incarnation)
    for row in rows:
        t = row.data.get("terms", {})
        obj = t.get("objective") or {}
        if (row.state != "active" or row.owner != actor or row.data.get("family") != ACTIVE
                or t.get("schema") != 1 or t.get("performer") != actor or obj.get("qualifying_actor") != actor
                or (obj.get("place"), obj.get("required_before"), obj.get("required_effect"), obj.get("required_after"))
                != (evidence.place, evidence.before, evidence.effect, evidence.after)):
            continue
        npc, ware = _host(ws, actor, t["issuer"])
        guest = ws.player_of(actor)
        if (not npc or ware.id != t["reward"] or t["place"] != guest.location
                or guest.room and guest.room_until > ws.minutes):
            return None
        return _reward(ws, actor, npc, ware, row, evidence=evidence)
    return None


def release_object(store, ref, incarnation, cause, minute):
    if config.LODGING_AGREEMENTS and incarnation:
        for row in store.agreements_on_object(ref, incarnation):
            if row.data.get("family") in (OFFER, ACTIVE):
                _end(store, row, cause, minute)


def lapse(ws):
    from engine import objects, pulse
    actor = ws.acting
    place = ws.player_of(actor).location
    out = []
    for row in _rows(ws.store, actor):
        t = row.data["terms"]
        obj = t["objective"]
        if obj:
            target = ws.store.load_entity(obj["target_ref"])
            if not target or target.data.get("incarnation") != obj["incarnation"]:
                fresh = ws.store.load_entity(row.ref)
                if fresh and fresh.state in ("offered", "active"):
                    out.append(_end(ws.store, fresh, "object_gone", ws.minutes))
                continue
            if target.state in ("here", "hidden", "broken") and objects._faded(target, ws.minutes):
                objects.change(ws.store, target, "gone", ws.minutes, "faded")
                out.append(ws.store.load_entity(row.ref))
                continue
        npc = ws.store.load_npc(t["issuer"]) if ws.store.npc_exists(t["issuer"]) else None
        if not npc or npc.gone:
            cause = "issuer_gone"
        elif t["shift_end"] and ws.minutes >= t["shift_end"]:
            cause = "day_over"
        elif (row.state == "offered" and place in ws.world.places and t["place"] in ws.world.places
              and pulse.town_of(ws.world, place) != pulse.town_of(ws.world, t["place"])):
            cause = "left_town"
        else:
            continue
        out.append(_end(ws.store, row, cause, ws.minutes))
    return out


def room_info(ws, actor, issuer):
    npc, _ = _host(ws, actor, issuer)
    if not npc:
        return False
    _show_booking(ws, actor)
    return True


def _show_booking(ws, actor):
    console.note(booking_line(ws, actor))


def booking_line(ws, actor):
    guest = ws.player_of(actor)
    if guest.room != guest.location or not guest.room_until:
        return f"Your room · {ws.place.name} · None"
    if guest.room_until <= ws.minutes:
        return trade_narration.room_receipt(guest.room_until, ws.minutes)
    return inventory.RULES["trade_receipts"]["room_answer"].format(
        until=trade_narration.room_deadline(guest.room_until, ws.minutes),
        remaining=clock.describe_duration(guest.room_until - ws.minutes))


def answer_status(ws, actor, issuer, *, terms=False, ref="", version=0):
    """(c154) A request for the guest's record reads the ledger before any reply can enter memory."""
    npc, _ = _host(ws, actor, issuer)
    if not npc:
        hosts = [n for n in ws.present if _host(ws, actor, n.id)[0]]
        if len(hosts) == 1:
            from engine import told
            console.note(told.say("arc_contact", ws.store.meta.turn, who=hosts[0].label(actor), place=ws.place.name))
            return True
        return False
    if terms:
        if ref:
            row = _exact(ws, actor, issuer, ref, version)
            if row is None:
                _stale(ws)
            else:
                _details(ws, actor, npc, row, inspection=True)
        else:
            for row in _rows(ws.store, actor):
                t = row.data["terms"]
                if t["issuer"] == issuer and t["place"] == npc.location:
                    _details(ws, actor, npc, row, inspection=True)
    _show_booking(ws, actor)
    return True
