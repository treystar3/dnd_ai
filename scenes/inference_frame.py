"""Internal addresses and public facts for an acting character's outcome reader."""
from engine import features, interpreter_context, items, objects, obligations, presence, typed_trade
from scenes import trade_narration, typed_market


def confirmed_offers(ws, rows):
    offers = []
    for entry in obligations.open_ones(ws.store, "shop_quote", who=ws.acting):
        terms = entry.data["terms"]
        if entry.owner != ws.acting or "expires" not in terms or terms.get("offered") is not None:
            continue
        q = typed_trade.Quote(**terms["listing"])
        if q.actor != ws.acting or q.seller != obligations.holder_of(entry):
            continue
        if not typed_market.offer_status(ws, entry, q, rows)[2]:
            continue
        offers.append(dict(id=entry.ref, seller=q.seller, kind=q.kind, item=q.key, count=q.count,
                           unit_copper=q.unit_price, total_copper=q.total))
    return offers


def conversation(ws, people):
    partner = ws.partner
    if not partner or partner.id not in people:
        return None
    origin = (ws.acting, ws.player_of(ws.acting).location, partner.id)
    previous = getattr(ws, "_conversation_origin", None)
    if not ws.convo and (not previous or previous == origin):
        return dict(speaker=partner.id, lines=[])
    if previous != origin or len(ws.convo) < 2 or ws.convo[-1][0] != partner.name:
        return None
    # (c186) A line of dialogue is what this buyer heard. Only the separate terms registry can authorize a sale.
    return dict(speaker=partner.id, lines=[["buyer", ws.convo[-2][1]], ["speaker", ws.convo[-1][1]]])


def previous_shelf_receipt(ws, actor, speaker, *, before_step=None):
    """An acknowledged shelf answer stays a question's answer even after prices or stock change."""
    with ws.store.transaction():
        record = ws.store.load_operations()
        turns = interpreter_context.previous(record, actor)
        if not turns:
            return
        last = turns[-1]
        if not last.get("single_action") or (before_step is not None and last["steps"] >= before_step):
            return
        operations = [op for op in record["ops"] if op["actor"] == actor and op["steps"] == last["steps"]]
        matches = [op for op in operations if op.get("purchase_authority")]
        if len(matches) != 1:
            return
        operation, = matches
        proof = operation["purchase_authority"]
        if proof.get("mode") != "price" or not proof.get("answered"):
            return
        terms = typed_trade.Quote(**proof["terms"])
        if ((terms.actor, terms.place, terms.seller) != (actor, ws.player_of(actor).location, speaker)
                or proof["answered"] != {"quantity": terms.count, "total_copper": terms.total}):
            return
        note = proof.get("price_note")
        page = last.get("page", ())
        if not note or [operation["id"], "listed_price", note] not in page:
            return
        owners = {operation["id"], *(op["id"] for op in operations if op["kind"] == "passage")}
        pending = ws.store.unshown()
        if owners.intersection(pending):
            return
        return terms, note, last["submitted"], owners, page


def last_price_answer(ws, speaker, rows, goods):
    # (c195) A price the character saw can identify a lot without becoming an offer or permission to pay.
    before = ws.input_count[0] if ws.input_count else None
    previous = previous_shelf_receipt(ws, ws.acting, speaker, before_step=before)
    if not previous:
        return
    terms, note, asked, owners, page = previous
    if not typed_trade.live_quote(terms, rows):
        return
    name, lot = typed_market.names(ws, terms, goods)
    if note != typed_market.price_line(lot, terms.total):
        return
    receipt = trade_narration.seller_quote(name, lot, terms.total, standing=False).public
    shown = receipt if any(op in owners and kind == "narration" and words == receipt for op, kind, words in page) else note
    return dict(seller=speaker, kind=terms.kind, item=terms.key, count=terms.count, total_copper=terms.total,
                asked=asked, shown=shown)


def build(ws):
    """Canonical IDs stay inside the engine. The model receives the outcome reader's public menu projection."""
    actor = ws.acting
    who = ws.player_of(actor)
    here = who.location
    place = ws.world.places[here]
    people = {n.id: dict(id=n.id, name=n.label(actor), role=n.role.replace("_", " "))
              for n in presence.people_for(ws, actor)}
    for hid, name, _, _ in ws.hire_people():
        people[hid] = dict(id=hid, name=name, role="hire")
    if mentor := ws.mentor_person():
        people["maren"] = dict(id="maren", name=mentor[0], role="companion")
    rows, goods = typed_market.catalog(ws, actor, refresh=False)
    counters = {}
    for r in rows:
        if r.kind == "mount":
            people.setdefault(r.seller, dict(id=r.seller, name="the stablemaster", role="stablemaster"))
        if r.seller not in people:
            continue
        single = typed_trade.Quote(actor, here, r.seller, r.kind, r.key, 1, r.unit_price)
        _, name = typed_market.names(ws, single, goods)
        purpose = goods[r.seller, r.kind, r.key][1].kind if r.kind == "ware" else r.kind
        counters.setdefault(r.seller, []).append(dict(id=r.key, name=name, kind=r.kind, purpose=purpose,
                                                     unit_copper=r.unit_price, available=r.available))
    shut = ws.shut_roads()
    exits = []
    if not who.road:
        for key in ws.world.neighbors(here):
            if not ws.shut_stretch(here, key, shut):
                target = ws.world.places[key]
                exits.append(dict(id=key, name=target.name, type=target.type))
    parts = [dict(id=p.ref, name=p.name) for p in features.offered(ws, here)
             if "private_account" not in p.data and "confidence_source" not in p.data]
    question = ws.store.load_question(actor)

    def visible_item(i):
        return dict(id=i.uid, name=items.display_name(i), count=i.quantity)

    def visible_object(e):
        return dict(id=e.ref, name=e.name, count=1)

    # (c186) World objects keep their own custody even when they have no inventory-item record.
    pack = [visible_item(i) for i in who.character.inventory]
    pack.extend(visible_object(e) for e in objects.carried(ws.store, actor))
    ground = [visible_item(i) for i in ws.ground_here()]
    ground.extend(visible_object(e) for e in objects.within_reach(ws, actor))
    equipment = [dict(visible_item(i), slot=slot) for slot, i in who.character.equipment.items()]
    talk = conversation(ws, people)
    if talk and (price := last_price_answer(ws, talk["speaker"], rows, goods)):
        talk["last_price_answer"] = price
    return dict(actor=actor, place=dict(id=here, name=place.name), balance_copper=who.character.coins,
                people=list(people.values()), exits=exits, features=parts,
                counters=[dict(seller=s, stock=stock) for s, stock in counters.items()],
                conversation=talk, offers=confirmed_offers(ws, rows),
                question=dict(kind=question["kind"], text=question["question"]) if question else None,
                pack=pack, ground=ground, equipment=equipment)
