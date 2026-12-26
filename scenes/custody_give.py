"""Read the authority for an ordinary transfer before anything leaves the actor's pack."""
import json
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel

from llm.gateway import LLMError, generate
from scenes import custody_address


class GiftInstruction(BaseModel):
    decision: Literal["withhold", "give_now"]
    recipient: str
    addressed_as: str


SYSTEM = (
    "Read the player's entire declaration in context. The proposed transfer is a candidate, "
    "not a fact. Choose give_now only when the player is personally handing that exact amount "
    "of that item to one clearly identified recipient, outright and now. An open offer, an exchange, a loan, a "
    "report, a quotation of someone else's instructions, a future or conditional action, an "
    "unclear addressee or a mismatch in item or quantity calls for withhold. Dialogue and gesture "
    "can together authorize an immediate gift. Return the recipient's ref independently. In addressed_as "
    "copy their name or role exactly as the player used it, or leave it empty for an implicit single "
    "listener. A plural or open invitation has no individual recipient. If withholding, leave both fields empty."
)


def authorized(scene, declaration, npc, item_name, count):
    who = scene.acting
    visible = custody_address.visible_people(scene, who)
    if npc.id not in visible or not any(n.id == npc.id and not n.gone for n in scene.present):
        return False
    refs = {key: f"p{i}" for i, key in enumerate(visible)}
    intended = refs[npc.id]
    people = {refs[key]: [s.lstrip("~") for s in aliases] for key, aliases in visible.items()}
    partner = refs.get(scene.partner.id, "") if scene.partner else ""
    # (c169) The reader must find the addressee without being told which NPC the original plan selected.
    context = {"declaration": declaration, "people": people,
               "current_interlocutor": partner, "proposed_transfer": {"item": item_name, "count": count}}
    try:
        answer = generate("audit_compare", SYSTEM, json.dumps(context, ensure_ascii=False), GiftInstruction,
                          temperature=0.0, retries=0, max_tokens=90, outside=True)
    except LLMError:
        return False
    return (answer.decision == "give_now" and custody_address.public_id(people, answer.recipient) == intended
            and custody_address.bound(people, declaration, intended, answer.addressed_as, partner=partner))


@dataclass(frozen=True)
class Gift:
    actor: str
    place: str
    recipient: str
    uid: str
    count: int
    contract: str
