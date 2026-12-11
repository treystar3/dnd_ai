"""Read the authority for an ordinary transfer before anything leaves the actor's pack."""
import json
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, StrictInt

from llm.gateway import LLMError, generate
from scenes import custody_address


class GiftInstruction(BaseModel):
    decision: Literal["withhold", "give_now"]
    recipient: str
    addressed_as: str


class ScopedGiftInstruction(GiftInstruction):
    count: StrictInt


SYSTEM = (
    "Read the player's entire declaration in context. The proposed transfer is a candidate, "
    "not a fact. Choose give_now only when the player is personally handing that exact amount "
    "of that item to one clearly identified recipient, outright and now. An open offer, an exchange, a loan, a "
    "report, a quotation of someone else's instructions, a future or {conditional} action, an "
    "unclear addressee or a mismatch in item or quantity calls for withhold. Dialogue and gesture "
    "can together authorize an immediate gift. Return the recipient's ref independently. In addressed_as "
    "copy their name or role exactly as the player used it, or leave it empty for an implicit single "
    "listener. A plural or open invitation has no individual recipient. If withholding, leave both fields empty."
)


def authorized(scene, declaration, npc, item_name, count, *, recipient=None, clarified="", prior=None, contract=None):
    who = scene.acting
    visible = custody_address.visible_people(scene, who)
    target = recipient if recipient is not None else npc.id
    if target not in visible or (npc is not None and not any(n.id == target and not n.gone for n in scene.present)):
        return False
    refs = {key: f"p{i}" for i, key in enumerate(visible)}
    intended = refs[target]
    people = {refs[key]: [s.lstrip("~") for s in aliases] for key, aliases in visible.items()}
    partner = refs.get(scene.partner.id, "") if scene.partner else ""
    # (c169) The reader must find the addressee without being told which NPC the original plan selected.
    context = {"declaration": declaration, "people": people,
               "current_interlocutor": partner, "proposed_transfer": {"item": item_name, "count": count}}
    if contract is not None:
        context["ready_contract"] = {"work": contract["title"], "item": item_name, "count": contract["count"]}
    if prior:
        context["prior_result"] = prior
        context["prior_target_ref"] = refs.get(prior.get("target"), "")
    if clarified:
        if custody_address.public_id(visible, clarified) != target:
            return False
        context["player_answer_to_who"] = clarified
    try:
        system = SYSTEM.format(conditional="still conditional" if prior else "conditional")
        if clarified:
            system += " Use player_answer_to_who only to fill the previous request's missing recipient."
        if contract is not None:
            system += (" Giving these contracted goods directly to the payer ordinarily surrenders them for the "
                       "existing job and its established reward. A plain immediate handover can authorize that. "
                       "Withhold if the player expressly intends a separate personal gift, declines the settlement, "
                       "or proposes a different deal. Independently identify the actual addressee.")
        if recipient is not None:
            system += (" In count independently identify how many are actually being given, one for an "
                       "unqualified singular article. If withholding, return zero.")
        if prior:
            system += (" For an action governed by an earlier outcome, compare every stated condition to "
                       "prior_result. Choose give_now if those facts establish the entire condition as "
                       "written and the gift is outright and immediate. A different or uncertain event, "
                       "opposite result or additional unsettled term calls for withhold.")
        answer = generate("audit_compare", system, json.dumps(context, ensure_ascii=False),
                          ScopedGiftInstruction if recipient is not None else GiftInstruction,
                          temperature=0.0, retries=0, max_tokens=90, outside=True)
    except LLMError:
        return False
    return (answer.decision == "give_now" and custody_address.public_id(people, answer.recipient) == intended
            and (recipient is None or answer.count == count)
            and custody_address.bound(people, clarified or declaration, intended, answer.addressed_as, partner=partner))


def material_words(scene, intent, mode):
    part = intent._compound
    if (part.mode != mode or part.actor != scene.acting or not part.target or part.target != intent.target
            or part.recipients != (part.target,) or part.item != intent.item or part.count != intent.count
            or intent.mark or intent.force or type(part.count) is not int or part.count < 1):
        return ""
    if part.requires != "none":
        prior = getattr(intent, "_compound_result", None)
        if (part.requires not in ("transfer", "success") or not getattr(intent, "_compound_prerequisite_met", False)
                or not isinstance(prior, dict) or prior.get("actor") != scene.acting
                or not part.deed or part.deed not in part.source):
            return ""
    # (c170) A receipt can establish the condition only alongside the player's original governing words.
    return "\n".join((part.source, *part.terms))


@dataclass(frozen=True)
class Gift:
    actor: str
    place: str
    recipient: str
    revision: int
    uid: str
    item: str
    count: int
    words: str
    contract: str = ""


def prepare(scene, intent):
    from engine import inventory, items, presence
    player = scene.player_of(scene.acting)
    words = material_words(scene, intent, "act")
    if not words or not intent.item or intent.count > inventory.RULES["most_at_once"]:
        return None
    target = intent.target
    npc = next((n for n in scene.present if n.id == target and not n.gone), None)
    hire = scene.hire_by_id(target)
    if npc is None and (not hire or hire not in presence.hires(scene) or player.party_mode != "with"):
        return None
    choice = scene.lot_for_action(player.character.inventory, intent, words, unambiguous=True)
    intent._lot_refusal = choice.refusal
    held = choice.item
    if held is None:
        return None
    contract = (scene.surrender_job(target, held, intent.count) if npc and player.quests
                and not (inventory.RULES["bind_typed_trades"] and scene.market_people_here()) else None)
    destination = npc.possessions if npc and not contract else []
    capacity = inventory.RULES["pack_slots"] if npc and not contract else len(player.character.inventory)
    fit, _ = inventory.plan_lot_move(player.character.inventory, destination, held.uid, intent.count, capacity)
    if fit != "ready":
        return None
    revision = scene.store.revision()
    clarified = getattr(intent, "_compound_answer", "").strip().rstrip(".!?")
    if (not authorized(scene, words, npc, items.display_name(held), intent.count, recipient=target, clarified=clarified,
                       prior=getattr(intent, "_compound_result", None), contract=contract)
            or intent._compound.terms):
        return None
    return Gift(scene.acting, player.location, target, revision, held.uid, intent.item, intent.count, words,
                str(contract["id"]) if contract else "")


def live(scene, intent):
    offer = getattr(intent, "_scoped_gift", None)
    player = scene.player_of(scene.acting)
    if (offer and (offer.actor, offer.place, offer.recipient, offer.revision, offer.item, offer.count, offer.words) ==
            (scene.acting, player.location, intent.target, scene.store.revision(), intent.item, intent.count,
             material_words(scene, intent, "act"))):
        return next((i for i in player.character.inventory if i.uid == offer.uid), None)
    return None
