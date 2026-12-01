"""A purchase rule's permitted writes, compared with the transaction's observed rows (c182)."""
from copy import deepcopy
from dataclasses import dataclass
import json

from core.models import Character, Entity, Item
from engine import clock, domain_events, entities, inventory, loadout, memory, obligations, operation, party, public_identity, reactions, streams, typed_trade


class UnverifiedPurchase(ValueError):
    pass


def require(ok, detail):
    if not ok:
        raise UnverifiedPurchase(detail)


def decoded(row):
    if row is None:
        return None
    return {k: json.loads(v) if k in ("json", "data") else v for k, v in row.items()}


def moved(entity, state, minute, why):
    previous = entity.state
    entities.transition(entity, state, minute, why)
    return domain_events.StateChanged(minute=minute, ref=entity.ref, of=entity.kind, name=entity.name,
                                      was=previous, now=state, why=why)


def entity_row(entity):
    return {k: getattr(entity, k) for k in ("ref", "kind", "state", "place", "owner", "deadline")} | {
        "json": entity.model_dump(mode="json")}


@dataclass(frozen=True)
class Expectation:
    terms: typed_trade.Quote | None
    transfer: bool
    offer: str
    choice: bool
    bid: int | None
    purpose: str


def expect(ws, terms=None, *, transfer=False, offer_ref="", choice=False, bid=None, purpose=""):
    """Bind the outside decision or selected listing before dispatch can change the requested transfer."""
    op = operation.current()
    require(op and hasattr(op, "material_baseline") and ws.acting == op.actor, "market decision needs its owner's operation")
    buyer = ws.player_of(ws.acting)
    if terms is not None:
        require(terms.actor == ws.acting and terms.place == buyer.location, "market decision belongs to a different customer or place")
    permitted = transfer and terms is not None and buyer.character.coins >= terms.total
    frozen = Expectation(terms, permitted, offer_ref, choice, bid, purpose)
    previous = getattr(op, "purchase_expected", frozen)
    require(previous == frozen, "a later handler changed the authorized purchase")
    if hasattr(op, "purchase_expected"):
        return
    op.purchase_expected = frozen
    if not frozen.transfer:
        op.market_changes = {}
        op.market_events = []
        op.market_journal = JournalWindow(ws.store)
        if bid is not None:
            expect_open_quote(ws, terms)
        if choice:
            from scenes import purchase_declaration, typed_market
            _, goods = typed_market.catalog(ws, ws.acting, refresh=False)
            op.market_question = purchase_declaration.choice_data(ws, terms, goods, purpose)


def expect_withdrawal(ws, row, cause="terms_changed"):
    op = operation.current()
    expected = getattr(op, "purchase_expected", None)
    if not expected:
        return
    terms = expected.terms
    require(not expected.transfer and terms and row.owner == ws.acting and row.links.get("npc") == terms.seller
            and row.data.get("family") == "shop_quote"
            and (row.ref == expected.offer if cause == "terms_changed" else hasattr(op, "market_new_quote")),
            "withdrawal is unrelated to the market decision")
    ent = row.model_copy(deep=True)
    why = obligations.reason(ent, "withdrawn", cause)
    ent.data["cause"] = cause
    op.market_events.append(moved(ent, "withdrawn", ws.minutes, why))
    op.market_changes["entities", ent.ref] = (entity_row(row), entity_row(ent))


def expect_open_quote(ws, quote, *, binding=False):
    from scenes import typed_market
    op = operation.current()
    expected = op.purchase_expected
    q = expected.terms
    require(q and (quote.actor, quote.place, quote.seller, quote.kind, quote.key, quote.count)
            == (q.actor, q.place, q.seller, q.kind, q.key, q.count)
            and (expected.offer and binding or expected.bid is not None and not binding),
            "new offer differs from the authorized market decision")
    rows, goods = typed_market.catalog(ws, ws.acting, refresh=False)
    require(typed_trade.live_quote(quote, rows), "new offer requires the current listing")
    _, title = typed_market.names(ws, quote, goods)
    terms = typed_market.offer_terms(ws, quote, expected.bid, binding=binding)
    op.market_new_quote = (quote, title, terms)
    for previous in obligations.open_ones(ws.store, "shop_quote", holder=quote.seller, who=ws.acting):
        expect_withdrawal(ws, previous, "replaced")


def enroll(ws, seller, key, name, price, lot, *, held=0, gear=False):
    op = operation.current()
    require(op and hasattr(op, "material_baseline") and not hasattr(op, "purchase_rule"),
            "a purchase needs its own observed operation")
    allowed = getattr(op, "purchase_expected", None)
    require(allowed and allowed.transfer, "goods were dispatched without present purchase authority")
    q = allowed.terms
    require((ws.acting, ws.player_of(ws.acting).location, seller.id, "stock" if gear else "ware", key, lot.quantity, price)
            == (q.actor, q.place, q.seller, q.kind, q.key, q.count, q.total)
            and allowed.offer == getattr(op, "purchase_offer", ""),
            "delegated purchase differs from the authorized lot, quantity, debit or offer")
    op.purchase_rule = Purchase(ws, seller, key, name, price, lot, held, gear)
    return op.purchase_rule


def player_defaults(body, actual, seed):
    char = body["character"]
    for member, actual_member in zip(body["party"], actual["party"]):
        if member.get("pronoun") != actual_member.get("pronoun"):
            party.pronoun_of(member, seed, body["party_used"])
    if any(char.get(k) != actual["character"].get(k) for k in ("prepared", "book_seen", "loadout_room")):
        prepared = Character.model_validate(char)
        loadout.settle(prepared)
        char.update(prepared=prepared.prepared, book_seen=prepared.book_seen, loadout_room=prepared.loadout_room)


def changes_in(writes):
    require(writes is not None and not writes.overflow, "material write capture exceeded its window")
    for subject, old, new in writes.changes():
        before, after = decoded(old), decoded(new)
        if before != after:
            yield subject, (before, after)


def save_telling(ws, writes):
    from engine import telling

    if not ws.__dict__.get("_telling_due"):
        return
    # (c182) Verify the writer's own memory after market writes, inside the same rollback boundary.
    record = deepcopy(telling.dump(ws))
    telling.save(ws)
    stored = ws.store._db.execute("SELECT json FROM kv WHERE key=?", (telling.ROW,)).fetchone()
    matches = stored is not None and json.loads(stored[0]) == record if record else stored is None
    require(not ws.store._later and matches, "incorrect telling on the market receipt")
    require(not writes.overflow and writes.rows.keys() <= {("kv", telling.ROW)}, "saving the telling changed other state")
    writes.rows.clear()


class JournalWindow:
    """Capture the existing ids eligible for the next retention check before any new events arrive."""
    def __init__(self, store):
        from storage.campaign import JOURNAL_CHECK, JOURNAL_KEEP
        self.last = store._db.execute("SELECT coalesce(max(seq),0) FROM event_log").fetchone()[0]
        distance = JOURNAL_CHECK - self.last % JOURNAL_CHECK
        self.trim_at = self.last + distance
        self.retired = set()
        if self.trim_at > JOURNAL_KEEP:
            self.retired = {r[0] for r in store._db.execute(
                "SELECT seq FROM event_log ORDER BY seq DESC LIMIT ? OFFSET ?", (JOURNAL_CHECK, JOURNAL_KEEP - distance))}

    def check(self, changes, count):
        from storage.campaign import JOURNAL_CHECK
        require(count <= JOURNAL_CHECK, "event capture exceeded a retention window")
        added = {key for (table, key, *_), (old, _) in changes.items() if table == "event_log" and old is None}
        require(added == set(range(self.last + 1, self.last + count + 1)), "missing or replaced journal event")
        if self.trim_at in added:
            for seq in self.retired:
                removed = changes.pop(("event_log", seq), None)
                require(removed and removed[0] and removed[1] is None, "journal retention differs from its window")


class Purchase:
    def __init__(self, ws, seller, key, name, price, lot, held, gear):
        self.page = None
        store, actor = ws.store, ws.acting
        buyer = ws.player_of(actor)
        self.terms = dict(buyer=actor, seller=seller.id, place=buyer.location, key=key, quantity=lot.quantity, debit=price)
        self.terms["kind"] = "stock" if gear else "ware"
        self.minute, self.turn = ws.minutes, store.meta.turn
        face = public_identity.visible_ref(buyer, actor)
        self.trade = domain_events.Traded(minute=self.minute, place=buyer.location, witnesses=(seller.id,), npc=seller.id,
                                          name=seller.label(actor), item=name, coins=price, bought=True, by=actor,
                                          public_subject=face if face != actor else "")
        self.expected = {}
        self.events = [self.trade]
        opening = operation.current().material_baseline
        self.meta, self.talk, self.visitors = opening["campaign"], opening["talk"], opening["visitors"]
        self.before_coins = buyer.character.coins
        self.before_pack = [i.model_dump(mode="json") for i in buyer.character.inventory]
        auth = getattr(operation.current(), "purchase_authority", None) or {}
        self.choice = auth.get("terms") if auth.get("mode") == "choice" else None
        if self.choice:
            require(self.choice == dict(actor=actor, seller=seller.id, key=key, place=buyer.location, kind=self.terms["kind"],
                                        count=lot.quantity, unit_price=price // lot.quantity) and price % lot.quantity == 0,
                    "chosen question differs from the settlement")
        self.action = ws.last_text[:80]
        self.offer_ref = getattr(operation.current(), "purchase_offer", "")
        if self.offer_ref:
            self.terms["offer"] = self.offer_ref
        # (c182) Predict the packer's stacks and assigned identities before delivery runs.
        packed = [i.model_copy(deep=True) for i in buyer.character.inventory]
        ids = streams.get("ids")
        state = ids.getstate()
        try:
            overflow = inventory.add(packed, lot, ws.pack_slots())
        finally:
            ids.setstate(state)
        self.pack = [i.model_dump(mode="json") for i in packed]
        self.delivery = (lot.quantity - (overflow.quantity if overflow else 0), overflow.quantity if overflow else 0)
        self.before_expected = {}
        self.shelf_units = {}
        self.before_stock = None
        if overflow:
            at = store.load_place(buyer.location)
            self.before_expected["places", at.id] = {"id": at.id, "json": at.model_dump(mode="json")}
            inventory.leave_on_ground(at, overflow, self.minute)
            self.expected["places", at.id] = {"id": at.id, "json": at.model_dump(mode="json")}
        self.relic = key.removeprefix("relic_") if gear and key.startswith("relic_") else ""
        self.barter = bool(ws.barter_pct())
        if gear and not self.relic:
            stock = store.load_npc(seller.id).stock
            self.before_stock = stock
            matching = [i for i in stock if i["uid"] == key]
            require(len(matching) == 1 and Item.model_validate(matching[0]) == lot, "selected gear differs from the saved lot")
            self.stock = [i for i in stock if i["uid"] != key]
        else:
            self.stock = None
        if held:
            from engine import situation_parts
            for source in situation_parts.held(store, seller.id, lot.good):
                self.before_expected["entities", source.ref] = entity_row(source)
                count = min(held, source.data["count"])
                self.shelf_units[source.ref] = count
                source.data["count"] -= count
                held -= count
                if not source.data["count"]:
                    self.events.append(moved(source, "sold_out", self.minute, "none left"))
                self.expected["entities", source.ref] = entity_row(source)
                if not held:
                    break
            require(not held, "insufficient units on the saved shelf")
        self.face = face
        self.bind_history(store)

    def check_delivery(self, stowed, paid):
        require(stowed is not None and tuple(part.quantity if part else 0 for part in stowed) == self.delivery
                and paid == self.terms["debit"], "reported fulfillment or price differs from enrolled terms")

    def bind_history(self, store):
        # (c182) A full memory or journal may retire only the rows due under its existing retention rule.
        e = self.trade
        self.about = f"deed:{e.kind}:{e.item}"[:80]
        self.importance = int(reactions.rule(e.kind)["memory"]["victim"].get("importance", 1))
        self.repeat = store._db.execute("SELECT id FROM npc_memory WHERE npc_id=? AND kind='experienced' AND about=? "
                                        "AND subject=? AND text=? AND forgotten=0 ORDER BY id DESC LIMIT 1",
                                        (e.npc, self.about, self.face, e.victim_line())).fetchone()
        self.memory_due = True
        self.retired_memory = None
        if not self.repeat:
            cap = memory.cap(e.npc, "experienced")
            oldest = store._db.execute("SELECT importance,minute,id FROM npc_memory WHERE npc_id=? AND kind='experienced' "
                                       "AND forgotten=0 ORDER BY importance,minute,id LIMIT ?", (e.npc, cap)).fetchall()
            if len(oldest) == cap:
                importance, minute, row_id = oldest[0]
                self.memory_due = (self.importance, self.minute) >= (importance, minute)
                if self.memory_due:
                    self.retired_memory = row_id
        self.journal = JournalWindow(store)

    def quote_close(self, old, new):
        if not old or not new:
            return False
        ent = Entity.model_validate(old["json"])
        if (ent.state != "offered" or ent.data.get("family") != "shop_quote"
                or ent.links.get("npc") != self.trade.npc or ent.owner != self.trade.actor):
            return False
        cause, state = new["json"]["data"].get("cause"), new["state"]
        terms = ent.data.get("terms", {}).get("listing", {})
        if not all(terms.get(k) == self.terms[v] for k, v in (("actor", "buyer"), ("seller", "seller"), ("place", "place"), ("key", "key"), ("kind", "kind"))):
            return False
        if self.offer_ref:
            promised_units = ent.data["terms"].get("lots")
            if promised_units is not None and self.shelf_units != promised_units:
                return False
            if (ent.ref != self.offer_ref or (state, cause) != ("taken", "agreed") or terms.get("count") != self.terms["quantity"]
                    or terms.get("unit_price", -1) * terms["count"] != self.terms["debit"]):
                return False
        elif (state, cause) not in {("withdrawn", "purchased"), ("withdrawn", "settled")}:
            return False
        why = obligations.reason(ent, state, cause)
        ent.data["cause"] = cause
        self.events.append(moved(ent, state, self.minute, why))
        return new == entity_row(ent)

    def memory(self, old, new):
        e = self.trade
        fields = dict(npc_id=e.npc, kind="experienced", subject=self.face, about=self.about,
                      source="self", forgotten=0, state="", minute=self.minute, turn=self.turn,
                      day=clock.day(self.minute), importance=self.importance)
        if old:
            repeat = {**old, "day": fields["day"], "minute": self.minute, "turn": self.turn,
                      "importance": max(old["importance"], fields["importance"]), "times": old["times"] + 1}
            return self.repeat == (old["id"],) and new == repeat
        return self.repeat is None and new == dict(fields, id=new["id"], text=e.victim_line(), times=1)

    def verify(self, ws, writes):
        changes = dict(changes_in(writes))
        req = self.terms
        subject = ("players", ws.store.active_player_slot)
        require(subject in changes, "purchase did not change buyer custody")
        old, new = changes.pop(subject)
        require(old and new and old["place"] == req["place"] and old["json"]["character"]["id"] == req["buyer"],
                "purchase buyer or place changed")
        body = deepcopy(old["json"])
        char = body["character"]
        player_defaults(body, new["json"], self.meta["seed"])
        require(char["coins"] == self.before_coins and char["coins"] >= req["debit"], "buyer balance changed before settlement")
        require(char["inventory"] == self.before_pack, "buyer custody changed before settlement")
        char["coins"] -= req["debit"]
        char["inventory"] = self.pack
        if self.relic:
            body["relics_bought"].append(self.relic)
        if self.barter or body["field"].get("barter", {}).get("until", self.minute + 1) <= self.minute:
            body["field"].pop("barter", None)
        require(new == dict(old, json=body), "purchase changed the wrong buyer fields, debit or lots")
        if self.stock is not None:
            subject = ("npcs", req["seller"])
            require(subject in changes, "purchase did not remove merchant stock")
            before, after = changes.pop(subject)
            require(before["json"].get("stock") == self.before_stock and after == dict(before, json=dict(before["json"], stock=self.stock)), "merchant stock differs from the sold lot")
        ground_credit = 0
        for subject, expected in self.expected.items():
            require(changes.pop(subject, None) == (self.before_expected[subject], expected), f"missing or different delivery at {subject}")
            if subject[0] == "places":
                ground_credit = expected["json"]["ground"][-1]["item"]["quantity"]
        if self.offer_ref:
            require(("entities", self.offer_ref) in changes, "accepted quote did not close")
        for subject in list(changes):
            if subject[0] == "entities" and self.quote_close(*changes[subject]):
                changes.pop(subject)
        memory_count = 0
        choice_consumed = False
        self.journal.check(changes, len(self.events))
        if self.retired_memory is not None:
            removed = changes.pop(("npc_memory", self.retired_memory), None)
            require(removed and removed[0] and removed[1] is None, "memory retention differs from its window")
        for subject, (before, after) in changes.items():
            table, key, *_ = subject
            ok = False
            if table == "event_log" and before is None and after:
                for e in self.events:
                    if (after["kind"], after["minute"], after["actor"], after["target"], after["text"], after["data"], after["action"]) == (
                            e.kind, self.minute, e.actor, e.target, e.text(), json.loads(json.dumps(e.data())), self.action):
                        self.events.remove(e)
                        ok = True
                        break
            elif table == "npc_memory" and after:
                ok = self.memory(before, after) and memory_count == 0
                memory_count += 1
            elif (self.choice and table == "kv" and after is None and before
                  and key in ("question", f"pending_question:{req['buyer']}")):
                question = before["json"]
                ok = question.get("data", {}).get("purchase_choice") == self.choice and not choice_consumed
                choice_consumed = ok
            elif table == "kv" and after:
                if key == "campaign":
                    ok = after["json"] == self.meta
                elif key == ws.store.character_key("talk"):
                    ok = after["json"] == self.talk
                elif key == "visitors":
                    ok = after["json"] == self.visitors
            require(ok, f"purchase made an unexplained change at {subject}")
        require(not self.choice or choice_consumed, "chosen question did not close")
        require(not self.events, "purchase omitted a required journal event")
        require(memory_count == int(self.memory_due), "purchase omitted the merchant memory")
        original = {i["uid"]: i["quantity"] for i in old["json"]["character"]["inventory"]}
        actual = new["json"]["character"]
        added = {i["uid"]: i["quantity"] - original.get(i["uid"], 0) for i in actual["inventory"]
                 if i["quantity"] != original.get(i["uid"], 0)}
        debit = old["json"]["character"]["coins"] - actual["coins"]
        credited = sum(added.values()) + ground_credit
        require(credited == req["quantity"], "observed custody does not account for the whole lot")
        gains = [row for row in operation.current().rows if row["kind"] == "gained"]
        require(len(gains) == bool(added) and
                (not gains or (gains[0].get("item") in added and gains[0].get("quantities") == added
                               and gains[0].get("lots") == list(added))),
                "receipt names different inventory lots than the buyer received")
        require(operation.current().result_facts == dict(bought=req["key"], quantity=credited, paid=debit, seller=req["seller"]),
                "purchase receipt differs from the observed transfer")
        if self.stock is not None or self.relic:
            self.shelf_units[req["key"]] = 1
        return {"terms": req, "observed": {"debit": debit, "quantity": credited, "seller_stock": self.shelf_units,
                                           "inventory": sum(added.values()), "ground": ground_credit, "lots": added}}


def verify_without_transfer(ws, op, expected, writes):
    """An inquiry, open offer or unavailable purchase can never settle anyone's goods or purse."""
    require(not expected.transfer, "authorized purchase has no independently verified fulfillment")
    require(not op.result_facts.get("bought") and op.deed_effect != "purchase", "unsettled purchase reported as complete")
    opening = op.material_baseline
    changes = dict(changes_in(writes))
    actor = ws.acting
    buyer = ("players", ws.store.active_player_slot)
    if buyer in changes:
        before, after = changes.pop(buyer)
        require(before and after and before["json"]["character"]["id"] == actor, "unexpected customer row on a market inquiry")
        body = deepcopy(before["json"])
        player_defaults(body, after["json"], opening["campaign"]["seed"])
        barter = body["field"].get("barter")
        if barter and barter["until"] <= ws.minutes:
            body["field"].pop("barter")
        require(after == dict(before, json=body), "nonpaying market action changed the customer's state")
    for key in ("campaign", "talk", "visitors"):
        stored_key = ws.store.character_key(key) if key == "talk" else key
        pair = changes.pop(("kv", stored_key), None)
        if pair:
            require(pair[1] and pair[1]["json"] == opening[key], f"nonpaying market action changed {key}")
    for subject, transition in op.market_changes.items():
        require(changes.pop(subject, None) == transition, "saved quote did not make its authorized transition")
    if getattr(op, "market_new_quote", None):
        q, title, terms = op.market_new_quote
        additions = [(subject, pair[1]) for subject, pair in changes.items() if subject[0] == "entities" and pair[0] is None]
        require(len(additions) == 1, "expected exactly one new seller quote")
        subject, row = additions[0]
        ref = subject[1]
        entity = Entity(ref=ref, kind="offer", state="offered", name=title[:120], since=ws.minutes, owner=actor,
                        links={"npc": q.seller}, data={"family": "shop_quote", "with": actor, "title": title,
                        "terms": terms, "key": f"shop_quote:{q.seller}"}, history=[[ws.minutes, "", "offered", ""]])
        require(row == entity_row(entity), "new seller quote differs from the agreed subject or price")
        changes.pop(subject)
        op.market_events.append(domain_events.StateChanged(minute=ws.minutes, ref=ref, name=entity.name,
                                                          of=entity.kind, was="", now=entity.state, why=""))
    first_actor = ws.store._first_question_actor()
    question_keys = {("kv", f"pending_question:{actor}")}
    if first_actor == actor:
        question_keys.add(("kv", "question"))
    questions = [subject for subject in question_keys if subject in changes]
    old_choice = (op.purchase_authority or {}).get("terms") if (op.purchase_authority or {}).get("mode") == "choice" else None
    if expected.choice:
        require(len(questions) == 1, "the focused market choice did not reach its owner")
        before, after = changes.pop(questions[0])
        if before:
            require(old_choice and before["json"].get("data", {}).get("purchase_choice") == old_choice,
                    "market choice displaced a different question")
        data = op.market_question
        wanted = dict(kind="clarify", question=data["question"], speaker="", turn=ws.store.meta.turn, data=data)
        require(after and after["json"] == wanted, "stored market choice differs from the displayed terms")
    elif old_choice and len(questions) == 1:
        before, after = changes.pop(questions[0])
        require(before and after is None and before["json"].get("data", {}).get("purchase_choice") == old_choice,
                "a different market choice was consumed")
    expected_events = op.market_events
    op.market_journal.check(changes, len(expected_events))
    journal_rows = [k for k in changes if k[0] == "event_log" and changes[k][0] is None]
    for i, (subject, e) in enumerate(zip(sorted(journal_rows), expected_events), 1):
        _, row = changes.pop(subject)
        require(row == dict(seq=op.market_journal.last + i, minute=e.minute, kind=e.kind, actor=e.actor,
                            target=e.target, text=e.text(), data=e.data(), action=ws.last_text[:80]),
                "market decision recorded an unrelated event")
    require(not changes, f"nonpaying market action made unexplained changes at {list(changes)[:3]}")

