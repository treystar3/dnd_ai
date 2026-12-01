"""Addressed public speech between characters at the same station (c209)."""
from engine import brief, ferry_order, operation, presence, public_identity, quarry
from engine.action_contracts import ASK, SAY
from engine.actions import TIME_COST
from scenes import contract_dialogue
from storage import contract_pages
from ui import console


def _sheets(ws, actor):
    if actor != ws.acting or ws.combat:
        return {}
    me = ws.player_of(actor)
    ferry = ferry_order.at(ws.store, me.location)
    offshore = set(ferry.data["passengers"]) if ferry and ferry.state == "away" else set()
    station = contract_dialogue._position(me)
    here = {s.character.id: s for s in ws.store.characters()
            if contract_dialogue._position(s) == station and (s.character.id in offshore) == (actor in offshore)
            and (s.character.health is None or s.character.health > 0)}
    if actor not in here or public_identity.visible_ref(me, actor) != public_identity.visible_ref(here[actor], actor):
        return {}
    return here


def visible_people(ws, actor):
    from llm.action_reading import Person
    result = []
    for who, sheet in sorted(_sheets(ws, actor).items()):
        if who != actor:
            label = quarry._player_label(sheet, who)
            result.append(Person(who, label, "player character", (label,)))
    return result


def terms(ws, goal):
    if goal.method not in (ASK.method, SAY.method) or goal.actor == goal.target:
        return None
    here = _sheets(ws, goal.actor)
    if goal.target not in here:
        return None
    me, listener = here[goal.actor], here[goal.target]
    offshore = ferry_order.offshore(ws.store, goal.actor, me.location)
    residents = [] if offshore else sorted(n.id for n in presence.people_at_station(ws, goal.actor))
    hires = sorted(m["id"] for m in presence.hires(ws, goal.actor) if m.get("id"))
    return dict(seat=goal.target, actor=goal.actor, target=goal.target, method=goal.method, words=goal.words,
                name=quarry._player_label(listener, goal.target), speaker_name=quarry._player_label(me, goal.actor),
                speaker_face=public_identity.visible_ref(me, goal.actor),
                target_face=public_identity.visible_ref(listener, goal.target), place=me.location, spot=me.spot,
                position=quarry.position_detail(me), offshore=offshore, minutes=TIME_COST["talk"],
                characters=sorted(here), residents=residents, hires=hires)


def perform(ws, goal, prepared, op):
    if operation.current() is not op or op.actor != goal.actor or not ws.store._depth:
        raise RuntimeError("Addressed speech requires its actor's open operation.")
    if not prepared or terms(ws, goal) != prepared:
        return None
    audience = prepared["characters"]
    if not contract_pages.has_room(ws.store, (who for who in audience if who != op.actor)):
        return None
    minute = ws.minutes
    words = operation.spoke(goal.words)
    speaker = prepared["speaker_face"]
    what = dict(speaker=speaker, recipient=prepared["target_face"], words=words, minute=minute,
                place=prepared["place"], position=prepared["position"])
    facts = [dict(kind=SAY.effect, observer=op.actor, **what)]
    if goal.method == ASK.method:
        facts.append(dict(kind=ASK.effect, method=goal.method, observer=op.actor, **what))
    else:
        facts[0]["method"] = goal.method
    listeners = [*audience, *prepared["residents"], *(f"hire:{uid}" for uid in prepared["hires"])]
    facts.extend(dict(kind="Heard", observer=who, **what) for who in listeners if who != op.actor)

    # (c209) Bystanders remember an attributed utterance without learning whether its claim is true.
    heard = {}
    for npc in ws.store.load_npcs(prepared["residents"]):
        contract_dialogue._remember(ws, npc, speaker, speaker, words, "heard", f"public_seat_dialogue:{op.id}")
        ws.store.save_npc(npc)
        heard[npc.id] = npc
    ws.residents = [heard.get(n.id, n) for n in ws.residents]
    ws.present = [heard.get(n.id, n) for n in ws.present]
    if ws.partner:
        ws.end_conversation()
    for member in presence.hires(ws, goal.actor):
        if member.get("id") in prepared["hires"]:
            log = member.setdefault("talk", [])
            log.append([prepared["speaker_name"], words])
            brief.page(log)

    page = console.as_shown("narrate", f'{prepared["speaker_name"]}: "{words}"')
    op.contract_witness_pages = {who: [page] for who in audience if who != op.actor}
    contract_pages.save(ws.store, op, op.contract_witness_pages)
    console.narrate(page)
    ws.advance(TIME_COST["talk"])
    elapsed = ws.minutes - minute
    if elapsed != prepared["minutes"]:
        raise ValueError("Speech time differed from the prepared native cost.")
    goal.check_result(goal.effect, op.actor, prepared["target"], words=words)
    return dict(method=goal.method, effect=goal.effect, branch="spoken", actor=op.actor, recipient=prepared["target"],
                words=words, reply="", elapsed=elapsed, listeners=listeners, changed=list(heard),
                facts=facts, page=page)
