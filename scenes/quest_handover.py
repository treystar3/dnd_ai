"""The particular contract an actor may settle with the payer here."""
import re
from dataclasses import dataclass

from engine import inventory, items, money, operation, quests
from ui import console


@dataclass(frozen=True)
class Choice:
    actor: str
    place: str
    revision: int
    recipient: str
    recipient_label: str
    contract: str
    title: str
    item: str
    uid: str
    lots: tuple[tuple[str, int], ...]
    count: int
    coins: int
    xp: int

    def public(self):
        return {"transfer_kind": "deliver_goods" if self.uid else "claim_completed_work",
                "recipient": self.recipient_label, "title": self.title, "item": self.item, "count": self.count,
                "reward_coins": self.coins, "reward_xp": self.xp}

    def terms(self):
        return {**self.public(), "actor": self.actor, "place": self.place, "payer": self.recipient,
                "contract": self.contract, "lots": [list(lot) for lot in self.lots]}


@dataclass(frozen=True)
class Selection:
    choice: Choice
    option: str
    offer_op: str
    answer_op: str

    def authorizes(self, scene, payer):
        op = operation.current()
        return (op is not None and op.id == self.answer_op and op.actor == scene.acting
                and _words(op.text) == _words(self.option) and self.choice.recipient == payer
                and self.choice in choices(scene, scene.acting, uid=self.choice.uid))


def _debit(job, pack, uid):
    if job["kind"] not in ("gather", "materials"):
        return "", "", (), 0
    for good in pack:
        if (not uid or good.uid == uid) and quests.wants(job, good):
            status, lots = inventory.plan_lot_move(pack, [], good.uid, job["count"], len(pack))
            if status == "ready":
                return items.display_name(good), good.uid, tuple((lot.uid, n) for lot, n in lots), job["count"]
    return None


def choices(scene, actor_id, *, uid=""):
    try:
        player = scene.player_of(actor_id)
    except ValueError:
        return []
    pack = player.character.inventory
    present = {npc.id: npc for npc in scene.present if not npc.gone and npc.location == player.location}
    clerk = scene.clerk_here()
    revision = scene.store.revision()
    offered = []
    for job in player.quests:
        if not quests.done(job, pack, player.quests):
            continue
        payer = (clerk.id if clerk else "") if job["guild"] else job.get("issuer")
        recipient = present.get(payer)
        if not recipient or not scene.recognizes_contract(recipient, job):
            continue
        debit = _debit(job, pack, uid)
        if debit is not None:
            offered.append(Choice(actor_id, player.location, revision, recipient.id, recipient.label(actor_id),
                                  str(job["id"]), job["title"], *debit, *scene.handin_reward(job)))
    return offered


def propose_give(scene, recipient, held, count, contract):
    uid = held.uid if held else ""
    matches = [j for j in choices(scene, scene.acting, uid=uid)
               if uid and (recipient, contract, uid, count) == (j.recipient, j.contract, j.uid, j.count)]
    if len(matches) == 1:
        preview(scene, matches[0])
    else:
        scene.refuse_for(scene.acting, "Kept.", needed_by_rest=False)


def preview(scene, choice):
    op = operation.current()
    if not op or choice not in choices(scene, scene.acting, uid=choice.uid):
        scene.refuse("The circumstances of that action have changed.")
        return
    # (c204) Only the actor's selection of this displayed offer can authorize the actual debit.
    selection = f"Settle offer {scene.store.revision() + 1}"
    terms = (f"Give {choice.count} {choice.item} to {choice.recipient_label}" if choice.uid
             else f"Claim payment from {choice.recipient_label}")
    question = (f"{terms} to complete '{choice.title}' for {money.words(choice.coins)} and {choice.xp} XP? "
                f"Type '{selection}' to accept or 'No' to decline.")
    scene.ask_next("clarify", question, data={"quest_handover": True, "actor": scene.acting, "selection": selection,
                                              "offer_op": op.id, "terms": choice.terms()})


def _words(text):
    return " ".join(text.casefold().strip().rstrip(".!").split())


def selection(text):
    return bool(re.fullmatch(r"settle offer [0-9]+", _words(text)))


def is_answer(text):
    return selection(text) or _words(text) in {"yes", "no"}


def answer(scene, asked, text):
    import config
    data = asked["data"]
    if not config.deed_rules_enabled() or data.get("actor") != scene.acting or _words(text) == "no":
        console.note("Kept.")
        return True
    if not is_answer(text):
        return None
    terms = data.get("terms") or {}
    lots = terms.get("lots") or []
    uid = lots[0][0] if lots else ""
    choice = next((job for job in choices(scene, scene.acting, uid=uid) if job.terms() == terms), None)
    if choice is None:
        scene.refuse("The circumstances of that action have changed.")
        return True
    if _words(text) != _words(data["selection"]):
        scene.ask_next("clarify", asked["question"], data=data)
        return True
    op = operation.current()
    if not op or not scene.turn_in(choice.recipient, selection=Selection(choice, data["selection"], data["offer_op"], op.id)):
        scene.refuse("The circumstances of that action have changed.")
    return True
