"""Scoped practical rulings become exact native object-change offers (c209)."""
import hashlib
import json
from dataclasses import asdict

import config
from core.models import Entity
from engine import act, act_object_scope, actor, body, clock, entities, objects, operation, physical_placement, targets
from llm.contracts import ActRuling


TRANSITIONS = {"broken": ("here", "broken"), "mended": ("broken", "here")}


def _subject(ws, who, ref, incarnation):
    from scenes import contract_physical
    row = next((r for r in contract_physical.public_subjects(ws, who).values()
                if r["kind"] == "item" and r["id"] == ref and r["incarnation"] == incarnation), None)
    if row is None:
        return None
    item = ws.store.load_entity(ref)
    if not item or item.owner or item.state not in {"here", "broken"}:
        return None
    # (c209) Detaching another thing, an anchored object, or a placed sign requires separate terms.
    pos = item.data["physical_item"]
    if (pos["support"] or pos["relation"] != "floor" or item.data.get("placement")
            or any((e.data.get("placement") or {}).get("anchor") == ref for e in objects.here(ws.store, item.place))):
        return None
    return item


def _targets(item):
    target = targets.Target("o1", "object", item.ref, f"{item.name} ({item.data.get('what', '')}, {item.state})",
                            state=item.state, tags=tuple(item.data.get("tags", ())))
    return targets.Targets([target])


def _terms(ws, item, ruling, feat, source):
    targets_ = _targets(item)
    if (ruling is None or ruling.sense != "yes" or ruling.stakes.check or ruling.stakes.hard or ruling.needs
            or ruling.requires or ruling.place_effect or set(ruling.uses) - {"o1"} or len(ruling.changes) != 1):
        return None
    change, = ruling.changes
    if (change.target != "o1" or change.becomes not in TRANSITIONS or change.to or change.who or change.about
            or change.needs or change.state or change.because not in {"skill", "force"}):
        return None
    checked = act.validate(ws, ws.acting, targets_, ruling, feat, source=source)
    alternative = (checked.ok and not checked.ruling.changes and checked.dropped == [(change, act_object_scope.UNBOUND)])
    if alternative:
        # (c209) The player's original method stays unresolved. Only a new exact control could authorize this effect.
        checked = act.validate(ws, ws.acting, targets_, ruling, feat, source=None)
    if (not checked.ok or checked.dropped or checked.deadly or checked.without or checked.ruling.sense != "yes"
            or checked.ruling.stakes.check or checked.ruling.stakes.hard or checked.ruling.changes != [change]):
        return None
    becomes = change.becomes
    before, after = TRANSITIONS[becomes]
    if item.state != before or after not in entities.L["object"]["moves"].get(before, ()):
        return None
    minutes = int(act.A["success_minutes"])
    verb = "Break" if becomes == "broken" else "Mend"
    label = f"{verb} {item.name} · {minutes} minutes"
    if alternative:
        label = f"Unresolved · {source}\nAvailable instead · {label}"
    return dict(method="Ruling", rule_version=1, actor=ws.acting, item=item.ref,
                item_incarnation=item.data["incarnation"], place=item.place, part=item.data.get("part", ""),
                revision=item.data["physical_item"]["revision"], before=before, after=after, becomes=becomes,
                appearance=item.data.get("what", ""), label=label, minutes=minutes,
                source_status="unresolved" if alternative else "recognized", alternative=alternative,
                source=source, feat=asdict(feat), ruling=ruling.model_dump(exclude={"why", "works", "answer", "instead"}))


def _cache_key(ws, who, item, scene, source):
    # (c209) The native cache uses the actor's bounded store. Bind even a no to the same object and public scene.
    witness = (1, who, ws.player_of(who).spot, clock.period(ws.minutes), item.ref, item.data["incarnation"],
               item.place, item.data.get("part", ""), item.data["physical_item"], scene.rows[0].tags,
               asdict(act.own_body(ws, who)), config.LODGING_AGREEMENTS, act.RULING_PROTOCOL,
               config.IMPROVISED_EFFECT_CHOICES, act.A["success_minutes"], " ".join(source.casefold().split()),
               act.request(ws, who, scene, "", "", scoped=True))
    payload = json.dumps(witness, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return "contract209 " + hashlib.sha256(payload.encode("utf-8")).hexdigest()


def keep(ws, prepared):
    op = operation.current()
    who = ws.acting
    if not op or op.actor != who or who != prepared["actor"] or not ws.store._depth:
        return
    item = _subject(ws, who, prepared["item"], prepared["incarnation"])
    if not item:
        return
    scene = _targets(item)
    key = _cache_key(ws, who, item, scene, prepared["source"])
    if key != prepared["key"]:
        return
    if act.kept(ws, who, scene, prepared["source"], key=key) is not None:
        act.use(ws, who, prepared["source"], key=key)
        return
    try:
        ruling = ActRuling.model_validate(prepared["ruling"], context=act.context(ws, scene))
    except ValueError:
        return
    act.keep(ws, who, scene, prepared["source"], ruling, key=key)


def candidates(ws, occ, *, remember=None):
    if (operation.current() or not getattr(ws.store, "contract_pilot", False) or not occ.get("ruling_eligible")
            or occ.get("method") != "Unknown" or occ.get("actor") != ws.acting or occ.get("scope") != "attempt"
            or occ.get("audience") != "ordinary" or occ.get("problem") or occ.get("guard") or occ.get("activity") != "alter_item"
            or occ.get("delegated") or occ.get("desired_effect") or occ.get("needs") is not None
            or occ.get("purpose") or set(occ.get("roles", {})) != {"item"}):
        return "unresolved", []
    item = _subject(ws, ws.acting, occ["roles"]["item"], occ.get("incarnations", {}).get("item"))
    if item is None:
        return "unavailable", []
    source = occ["source"]
    scene = _targets(item)
    key = _cache_key(ws, ws.acting, item, scene, source)
    ruling = act.kept(ws, ws.acting, scene, source, key=key)
    if ruling is None:
        ruling = act.ask(ws, ws.acting, scene, source, source, scoped=True)
    if remember is not None and ruling is not None:
        remember.append(dict(actor=ws.acting, item=item.ref, incarnation=item.data["incarnation"],
                             source=source, key=key, ruling=ruling.model_dump()))
    terms = _terms(ws, item, ruling, body.reading(ws, ws.acting, source), source)
    return ("ready", [terms]) if terms else ("unresolved", [])


def _selected_alternative(ws, op, terms, occurrence, authority):
    from scenes import contract_program
    current = ws.store.load_question(ws.acting)
    if not current or not authority:
        return False
    selected = contract_program.selected(ws, op.text, authority)
    if (not selected or selected.mode != "program_run" or
            (contract_program.saved(current) or {}).get("plan") != selected.program["plan"]):
        return False
    return any(str(s["occurrence"]["id"]) == str(occurrence) and s.get("terms") == terms and not s.get("blocked")
               for s in selected.program["steps"][selected.program["cursor"]:])


def apply(ws, terms, *, occurrence, authority=None):
    op = operation.current()
    if (not op or op.actor != ws.acting or actor.current() is not ws.actor or terms.get("actor") != ws.acting
            or terms.get("becomes") not in TRANSITIONS):
        return dict(status="stale", text="", facts=[])
    item = _subject(ws, ws.acting, terms["item"], terms["item_incarnation"])
    if not item:
        return dict(status="stale", text="", facts=[])
    try:
        ruling = ActRuling.model_validate(terms["ruling"], context=act.context(ws, _targets(item)))
        feat = body.read(**terms["feat"])
    except (KeyError, TypeError, ValueError):
        return dict(status="stale", text="", facts=[])
    if _terms(ws, item, ruling, feat, terms["source"]) != terms:
        return dict(status="stale", text="", facts=[])
    if terms["alternative"] and not _selected_alternative(ws, op, terms, occurrence, authority):
        return dict(status="stale", text="", facts=[])
    minute = ws.minutes
    objects.change(ws.store, item, terms["after"], minute, "an act", actor_id=ws.acting, effect=terms["becomes"])
    ws.advance(terms["minutes"])
    fact = dict(kind="ObjectStateChanged", actor=ws.acting, item=item.ref, item_incarnation=item.data["incarnation"],
                before=terms["before"], after=terms["after"], effect=terms["becomes"], occurrence=str(occurrence),
                minute=minute, rule_version=1)
    return dict(status="committed", text=f"{item.name[:1].upper()}{item.name[1:]} is {terms['becomes']} now.",
                facts=[fact], source_status=terms["source_status"], selected_alternative=terms["alternative"])


def verify_writes(ws, terms, result, writes):
    if writes is None or writes.overflow:
        raise ValueError("Missing scoped ruling write window")
    performed = result["status"] == "committed"
    facts = result["facts"]
    if len(facts) != int(performed):
        raise ValueError("Scoped ruling lacks its unique native fact")
    seen = False
    for key, before, after in writes.changes():
        if key[0] != "entities":
            continue
        if not performed or not before or not after or key[1] != terms["item"] or seen:
            raise ValueError("Scoped ruling wrote an unrelated entity")
        seen = True
        fact, = facts
        expected = Entity.model_validate_json(before["json"])
        minute = ws.minutes - terms["minutes"]
        if (expected.kind != "object" or expected.state != terms["before"]
                or expected.data.get("incarnation") != terms["item_incarnation"]
                or fact["kind"] != "ObjectStateChanged" or fact["actor"] != ws.acting or fact["item"] != expected.ref
                or fact["item_incarnation"] != terms["item_incarnation"] or fact["minute"] != minute
                or (fact["before"],fact["after"]) != TRANSITIONS[terms["becomes"]] or fact["effect"] != terms["becomes"]):
            raise ValueError("Scoped ruling changed different native terms")
        if config.LODGING_AGREEMENTS:
            expected.data["condition"] = terms["becomes"]
        physical_placement.displaced(expected)
        expected.data["touched"] = minute
        entities.transition(expected, terms["after"], minute, "an act")
        if (json.loads(after["json"]) != expected.model_dump(mode="json") or any(
                after[k] != getattr(expected, k) for k in ("ref", "kind", "state", "place", "owner", "deadline"))):
            raise ValueError("Scoped ruling changed material outside the selected object transition")
    if performed != seen:
        raise ValueError("Scoped ruling receipt and saved object differ")
