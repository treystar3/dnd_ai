"""(c102) Claims in a passage about a particular lock or failed item transfer, checked against this character's outcomes."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from engine import encounter_prose, hygiene, ledger, locks, objects, operation

_IN = {"pick_up", "steal", "buy"}
_OUT = {"give", "drop", "sell"}
_TAKE = r"(?:take|took|grab|grabbed|pocket|pocketed|collect|collected|receive|received|buy|bought|pick up|picked up)"
_HAND = r"(?:give|gave|hand|handed|pass|passed|drop|dropped|sell|sold)"
_MOVE_OPEN = r"(?:(?:click|swing|spring|slide|fall|pop|creak)(?:s|ing|ed)?|sprang|slid|swung|fell)\s+open"
_OPEN = rf"(?:opens|opened|unlocks|unlocked|gives way|(?:is|stands|hangs) (?:now )?(?:open|unlocked)|{_MOVE_OPEN})"
_SENTENCES = re.compile(r"(?<=[.!?;])\s+|\n+")
_CLAUSES = re.compile(r"\s+(?:but|as|while)\s+")
_UNSETTLED = re.compile(r"\b(?:if|unless|instead of|rather than|before you can|wish|imagine|pretend|whether|could|might|would|almost|nearly|never|without|"
                         r"unable|cannot|not|fails? to|attempt(?:s|ed)? to|tr(?:y|ies|ied) to)\b|\b\w+n['’]t\b", re.I)
_ARTICLE = r"(?:(?:the|a|an|your|that|this|my|his|her|their|its)\s+)?"
_TRANSFER = re.compile(rf"\byou\s+(?P<verb>{_TAKE}|{_HAND}|slip|slide|tuck|put|stow)\s+(?P<object>[^.!?;,]+)")
_PLACED = re.compile(r"\s+(?:away|in(?:to)? your (?:pack|bag|pocket|satchel|pouch))\b")
_END_OBJECT = re.compile(r"\s+(?:from|off|out|to|at|with|and|before|after|while|into|in)\s+")
_POSSESSION = re.compile(r"^(?P<object>[^,.:;?!]+?)\s+(?:is|lies|rests|sits|lands|settles)(?: now)? (?:in|into) your "
                         r"(?:pack|bag|pocket|satchel|pouch|hands?)\b")
_CONTENTS = re.compile(r"\b(?:(?:its|the interior) contents (?:are |were )?(?:revealed|exposed|visible|include|consist)"
                       r"|(?:gap|crack) (?:in|under|beneath) (?:the|its) (?:lid|door) reveals"
                       r"|(?:inside|within) (?:sits?|rests?|lies?|lie|are|is) (?:a|an|some|several|two|three|\d+))\b")
_OPEN_CONTAINER = re.compile(r"\b(?:the|a|an) open (?:[\w'-]+\s+){0,2}(?:" + "|".join(objects.O["tags"]["container"]) + r")\b")


def _label(name: str) -> str:
    bare = re.sub(r"^(?:the|a|an)\s+", "", name.strip().lower())
    return _ARTICLE + re.escape(bare) if bare else r"(?!)"


@dataclass
class Facts:
    closed: set[str]
    failed_locks: set[str]
    transfers: set[tuple[str, str]]
    held: set[str] = field(default_factory=set)
    untold: list[dict] = field(default_factory=list)
    aliases: dict[str, str] = field(default_factory=dict)
    encounter: encounter_prose.Observation | None = None
    encounter_rows: list[dict] = field(default_factory=list)
    arrived: str = ""
    receipt_passage: list[dict] = field(default_factory=list)

    def untell_rejected(self) -> None:
        # (c268) A rejected draft cannot consume facts still owed alongside a receipt.
        for row in self.receipt_passage:
            row.pop("told", None)

    def shown_success(self) -> bool:
        return any(row.get("shown") and row["kind"] not in ("failed", "refused", "not_done") for row in self.receipt_passage)

    def mark_encounter_told(self):
        # (c111) Later passages in the same input need not announce this sighting a second time.
        for row in self.encounter_rows:
            row["told"] = True

    def visible_passage(self, text: str) -> str:
        return hygiene.unstage(hygiene.unnote(text)).strip() if self.encounter else text

    def contradicts(self, text: str) -> bool:
        return bool(self.conflict(text))

    def feedback(self, text: str) -> str:
        conflict = self.conflict(text)
        if not conflict:
            return ""
        direction, name = conflict
        if direction == "encounter":
            return name
        if direction == "lock":
            return f"{name} is still locked. Do not open it or reveal its contents."
        if direction == "in":
            return f"The player did not obtain {name}. Keep it out of this transfer."
        return f"The player did not give up {name}. Do not describe it changing hands."

    def conflict(self, text: str) -> tuple[str, str] | None:
        if self.encounter and (why := self.encounter.feedback(self.visible_passage(text))):
            return "encounter", why
        if not (self.closed or self.transfers):
            return None
        implied_contents = True
        for sentence in _SENTENCES.split(text.lower()):
            if "?" in sentence or re.match(r"\s*(?:if|unless|imagine|suppose)\b", sentence):
                continue
            for clause in _CLAUSES.split(sentence):
                if _OPEN_CONTAINER.search(clause):
                    implied_contents = False
                elif any(re.search(rf"\b{_label(name)}\b", clause) for name in self.failed_locks):
                    implied_contents = True
                if not _UNSETTLED.search(clause) and (conflict := self.claim(clause.strip(), implied_contents)):
                    return conflict
        return None

    def claim(self, part: str, implied_contents: bool) -> tuple[str, str] | None:
        for lock in self.closed:
            name = _label(lock)
            if short := self.aliases.get(lock):
                name = rf"(?:{name}|(?:the|this|that|its)\s+{re.escape(short)})"
            if re.search(rf"\b{name}\s+{_OPEN}\b|\byou\s+(?:open|opened|unlock|unlocked)\s+{name}\b"
                         rf"|\b(?:inside|within)\s+{name}\s+(?:sits?|rests?|lies?|lie|are|is|you (?:see|find))\b", part):
                return "lock", lock
        if len(self.failed_locks) == 1 and ((implied_contents and _CONTENTS.search(part)) or re.search(
                rf"\b(?:the|its)\s+(?:lock|latch|mechanism|machinery|tumblers?)\s+(?:\w+\s+before\s+)?{_OPEN}\b", part)):
            return "lock", next(iter(self.failed_locks))
        for claim in _TRANSFER.finditer(part) if self.transfers else ():
            verb, item = claim.group("verb", "object")
            if verb in ("slip", "slide", "tuck", "put", "stow"):
                held = _PLACED.search(item)
                if not held:
                    continue
                item = item[:held.start()]
            item = _END_OBJECT.split(item, maxsplit=1)[0]
            direction = "out" if re.fullmatch(_HAND, verb) else "in"
            if any(flow == direction and objects.needs_failed_item(denied, item) for flow, denied in self.transfers):
                return direction, item
        possession = _POSSESSION.search(part) if self.transfers else None
        if possession:
            item = possession["object"]
            if any(flow == "in" and objects.needs_failed_item(denied, item) for flow, denied in self.transfers):
                if not any(objects.same_thing(owned, item) for owned in self.held):
                    return "in", item
        return None


def read(ws, actor_id: str, site) -> Facts:
    """A successful later step can open the same lock or supply the same item."""
    actor = ws.player_of(actor_id)
    places = {actor.location: site}
    closed = {lock["name"] for lock in site.locks if not locks.is_open(lock)}
    failed_locks, transfers, untold, succeeded = set(), set(), [], set()
    rows = ledger.this_turn()
    receipt_passage = [r for r in rows if r.get("shown") and not r.get("told") and r.get("of") == actor_id]
    represented = set()
    for row in rows:
        if row.get("kind") in ("failed", "refused") and row.get("of") == actor_id:
            after = row.get("after") or {}
            if after.get("lock_id"):
                place = after["place"]
                if place not in places:
                    places[place] = ws.store.load_place(place)
                for lock in places[place].locks:
                    if lock["id"] == after["lock_id"] and not locks.is_open(lock):
                        failed_locks.add(lock["name"])
                        closed.add(lock["name"])
            item = after.get("item") or after.get("ware")
            step = row.get("step")
            if item and step in _IN | _OUT:
                transfers.add(("in" if step in _IN else "out", item))
        elif (row.get("passage_only") and row.get("facts") and not row.get("told") and not row.get("shown")
              and row.get("of", actor_id) == actor_id):
            untold.append(row)
            represented.add(id(row))
    for op in [*ws.line_ops, operation.current()]:
        if op is None:
            continue
        represented.update(op.reported_rows)    # (c272) A shop's own receipt already covers its exact purse row.
        for who, flow, what, row in op.transfers:
            if who != actor_id:
                continue
            name = re.sub(r" x\d+$", "", what)
            if flow == "left":
                transfers.add(("in", name))
            else:
                succeeded.add((flow, name))
                if row and not row.get("told") and not row.get("shown"):
                    untold.append({"kind": row["kind"], "facts": {"what": what}})
                    represented.add(id(row))
    if receipt_passage:
        for row in rows:
            if (row.get("of") == actor_id and not row.get("shown") and not row.get("told") and id(row) not in represented
                    and row["kind"] not in ("failed", "refused", "not_done")):
                if row.get("facts"):
                    untold.append(row)
                if row.get("say"):
                    receipt_passage.append(row)
    transfers = {(flow, item) for flow, item in transfers if not any(
        flow == actual and objects.same_thing(item, name) for actual, name in succeeded)}
    aliases = {}
    heads = {}
    for place in places.values():
        for lock in place.locks:
            head = lock["name"].lower().split()[-1]
            heads.setdefault(head, []).append(lock["name"])
    for head, names in heads.items():
        if len(names) == 1 and names[0] in closed:
            aliases[names[0]] = head
    held = set()
    if any(flow == "in" for flow, _ in transfers):
        held = {i.name for i in (*actor.character.inventory, *actor.character.key_items, *objects.carried(ws.store, actor_id))}
    encounter = encounter_prose.read(ws, actor_id, rows)
    spoken = [r for r in rows if r.get("of") == actor_id and (r.get("quarry_stage") or r.get("observation"))] if encounter else []
    arrived = next((r["name"] for r in reversed(rows) if r.get("kind") == "moved" and not r.get("told")
                    and r.get("of", actor_id) == actor_id and r.get("name") and r.get("ref") == actor.spot), "") if encounter else ""
    return Facts(closed, failed_locks, transfers, held, untold, aliases, encounter, spoken, arrived, receipt_passage)
