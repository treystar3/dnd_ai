"""Road aid consumes a present traveler's need when a committed attempt removes it (c210)."""

from engine import operation, roads


def establish(ws, actor_id, road, npc, event):
    """Only the ordinary stop event can attach this weight to its own new NPC."""
    aid = road["aid"]
    text = getattr(event, "aid_condition", "").strip()
    if (not roads.R["condition_needs"] or not text or text != aid["need"] or event.effects
            or ws.player_of(actor_id).location != road["id"] or npc.location != road["id"]
            or npc.gone or ws.store.player_text(npc.id) is not None):
        return
    from engine import road_aid_writes
    op = operation.current()
    condition = {
        "id": f"need:{road['id']}:{npc.id}", "holder": npc.id, "incarnation": road["id"],
        "text": text, "weight": "need", "perceptible": "present", "lasts": "until_removed",
        "source": {"kind": "road_event", "stop": road["id"], "operation": op.id if op else "", "actor": actor_id},
    }
    road_aid_writes.authorize_creation(ws, actor_id, condition)
    aid["condition"] = condition


def doing(need):
    return roads.R["aid_doing"].format(need=need)


def held_doings(ws, actor_id, place):
    """(c210) The holder of every pending road need at `place`, with the need as their doing: a fact of the person, so shared by every
    character who sees them. `actor_id`'s own record is the live one and always wins; the others' are as saved, read only on shared
    travel."""
    if not roads.is_stop(ws.world, place):
        return {}
    states = {actor_id: ws.player_of(actor_id)}
    from scenes import shared_road
    if shared_road.active(ws):
        for state in ws.store.characters():
            states.setdefault(state.character.id, state)
    out = {}
    for state in states.values():
        road = state.road or {}
        aid = road.get("aid") or {}
        if aid and road.get("id") == place and state.location == place and not aid.get("helped"):
            out[aid["who"]] = doing(aid["need"])
    return out


def hold_doing(ws, actor_id, npc, aid):
    """(c210) The road gives its holder the pending need as their doing, saved on the person."""
    npc.activity = doing(aid["need"])
    ws.store.save_npc(npc)


def release_doing(ws, actor_id, aid):
    """(c210) Settled or left behind, the holder takes up an ordinary doing again, unless another pending need still holds them."""
    from engine import doings
    place = ws.player_of(actor_id).location
    npc = next((n for n in ws.present if n.id == aid["who"]), None)
    if npc is None and ws.store.npc_exists(aid["who"]):
        npc = ws.store.load_npc(aid["who"])
    if npc is None or npc.activity != doing(aid["need"]) or npc.id in held_doings(ws, actor_id, place):
        return
    kind = ws.world.places[npc.location].type if npc.location in ws.world.places else ""
    taken = {n.activity for n in ws.present if n.id != npc.id}
    npc.activity = doings.doing_for(npc, ws.store.meta.seed, ws.minutes, taken, place_type=kind)
    ws.store.save_npc(npc)


def option(ws, actor_id):
    """The ordinary reader and narrator share the visible stop and recipient, including after reopen."""
    player = ws.player_of(actor_id)
    road = player.road
    if not road or road.get("id") != player.location or not (aid := road.get("aid")):
        return None
    holder = aid["who"]
    if not any(n.id == holder and n.location == player.location and not n.gone for n in ws.present):
        return None
    condition = aid.get("condition") or {}
    active = (condition.get("holder") == holder and condition.get("incarnation") == road["id"]
              and condition.get("weight") == "need" and not condition.get("removed"))
    return {"id": "attempt_aid", "holder": holder, "stop": road["id"], "need": aid["need"],
            "condition": condition["id"] if active else "", "helped": bool(aid.get("helped"))}


def holder_label(ws, actor_id, option):
    """(c210) How this actor's scene names the option's holder ("the merchant"), or "" when they are not among the people here."""
    from engine import presence
    holder = next((n for n in presence.people_for(ws, actor_id) if n.id == option["holder"] and not n.gone), None)
    return holder.label(actor_id) if holder is not None else ""


def native_effect_fits(ws, actor_id, targets, ruling):
    """An inverse-only feature change needs a live state on the chosen feature to undo."""
    from engine import act, features
    if ruling.needs or ruling.place_effect or not ruling.changes:
        return True
    for change in ruling.changes:
        target = targets.get(change.target)
        if not target or target.kind != "part":
            return True
        spec = features.F["becomes"].get(act.feature_state(change))
        if not spec or spec.get("shows"):
            return True
        feature = ws.store.load_entity(target.ref)
        if feature and feature.place == ws.player_of(actor_id).location and set(spec.get("undoes", ())).intersection(
                features.now_of(feature, ws.minutes)):
            return True
    return False


def remove(ws, actor_id, condition_id, text):
    """Recheck the offered incarnation at commit. Its first causal removal owns the single settlement. (c210) Only with a yes of the
    relief check held by the operation open now, for this actor, this condition and the words `text` the attempt was judged on."""
    from engine import road_relief
    op = operation.current()
    if not op or op.actor != actor_id or not condition_id:
        return False
    if text is None or not road_relief.granted(actor_id, condition_id, text):
        return False
    current = option(ws, actor_id)
    if not current or current["condition"] != condition_id or current["helped"]:
        return False
    from engine import road_aid_writes
    road = ws.player_of(actor_id).road
    aid = road["aid"]
    condition = aid["condition"]
    road_aid_writes.authorize_removal(ws, actor_id, condition)
    condition["removed"] = {"kind": "attempt", "actor": actor_id, "operation": op.id}
    ws.settle_road_aid(road, aid)
    return True


def unrelieved(ws, actor_id, option, text):
    """Plain help the relief check did not count: told to the narrator as an attempt that changes nothing, no die drawn, nothing
    ruled, removed or paid; the default check's time is still spent."""
    from engine import world_improv
    aid = ws.player_of(actor_id).road["aid"]
    default = roads.R["aid_weights"][aid["condition"]["weight"]]["default_overcome"]
    show_status(option["need"], False)
    ws.narrate(f"THE GAME HAS DECIDED: the player attempts this ({world_improv.what_of(text)}). It does nothing for the need here "
               f"({option['need'].removesuffix('.')}), which remains as it was. Show the attempt as it would be seen, and nothing it "
               "would change.", text)
    return default["minutes"]


def show_status(need, relieved):
    """(c210) The ticker's one line for an attempt on a road need: the need's status, never the die (the owner's D5)."""
    from ui import console
    console.ledger(f"{'Resolved the earlier need' if relieved else 'The need remains'}: “{need}”")


def attempt_status(degree):
    """How an attempt on a road need left it, as the narrator is told."""
    return "The attempt relieved the need." if degree in ("success", "strong success") else "The attempt did not relieve the need."


def tell_attempt(ws, text, degree, cost=""):
    """(c210) One wording for an attempt on a road need, ruled or rolled on the stop's default check: queued, told after commit."""
    from engine import act_outcome
    act_outcome.tell(ws, f"METHOD ATTEMPTED (the player's words): {text}\n"
                         f"OUTCOME OF THIS ATTEMPT: {degree}. {attempt_status(degree)}{cost}")


def default_attempt(ws, actor_id, option, text):
    """Resolve ordinary effort against this visible need, tell how it went, and return its total time charge."""
    from engine import checks, ledger, road_aid_writes, road_relief, ruling
    if not road_relief.granted(actor_id, option["condition"], text):   # (c210) a caller's fault: never a die drawn for a need not judged yes
        raise ValueError("The road need changed during its check: no yes of the relief check for this need and these words")
    aid = ws.player_of(actor_id).road["aid"]
    default = roads.R["aid_weights"][aid["condition"]["weight"]]["default_overcome"]
    check = default["check"]
    hard = default["hard_by_tier"][aid["tier"]]
    road_aid_writes.authorize_attempt(ws, actor_id)
    odds = ruling.odds(ws, actor_id, "attempt", {"check": check, "hard": hard})
    degree, _ = checks.roll(odds, ws.rng, c=ws.player_of(actor_id).character)
    success = degree in {"success", "strong success"}
    if success and not remove(ws, actor_id, option["condition"], text):
        raise ValueError("The road need changed during its check")
    show_status(option["need"], success)
    ledger.add("happened", activity="need_check", of=actor_id, holder=option["holder"], condition=option["condition"],
               check=check, hard=hard, degree=degree, minutes=default["minutes"], removed=success)
    # (c210) told as a ruling tells a strong success nothing enables: the engine gives nothing more for one here
    tell_attempt(ws, text, "success" if degree == "strong success" else degree)
    return default["minutes"]
