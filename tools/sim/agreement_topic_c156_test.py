"""An action about lodging keeps its actual purpose through the normal world turn."""
import sys
sys.path.insert(0, ".")

import config
import simlib
from engine import inventory, operation
from scenes import trade_narration


config.LODGING_AGREEMENTS = True
inventory.RULES["bind_typed_trades"] = False
stub = simlib.Stub("warrior", 8)
simlib.install(stub)
stub.a_AuditVerdict = lambda *_: {"matches": True, "reason": "Matches the stated action."}
shown = simlib.quiet_console()
failed = []


def check(label, ok, detail):
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        print(detail)
        failed.append(label)


game = simlib.campaign("agreement_topic_c156_test", seed=8, minutes=660, location="tilted_plough")
try:
    scene = game.scene
    scene.enter("tilted_plough")
    guest = scene.player_of(scene.acting)
    host = next(n for n in scene.present if n.role == "innkeeper")
    room = next(w for w in scene.wares_of(host) if w.kind == "room")
    price = scene.quote_ware(host, room).price
    coins = guest.character.coins

    def play(line, kind, purpose="ordinary", **fields):
        st = dict(kind=kind, purpose=purpose, topic="booking", source=line, **fields)
        stub.a_AgreementPlan = lambda *_: {"actions": [st]}
        shown.clear()
        scene.play(line)
        return " ".join(text for _, text in shown)

    for purpose, line in (("reported", "The server says I paid the matron for a room."),
                          ("conditional", "If the sound of rain keeps me awake, I will pay for the room."),
                          ("question", "Did I pay for a room here?")):
        page = play(line, "buy", purpose, stance=purpose, target=host.id, ware=room.id)
        check(purpose + " words about payment cannot buy a room", "None" in page and not guest.room
              and guest.character.coins == coins, page)

    page = play("I pay the matron the 50 copper for tonight's room.", "buy", target=host.id, ware=room.id)
    check("paying for a room reaches the ordinary purchase and grants exactly one stay",
          guest.room == guest.location and guest.room_until > scene.minutes and guest.character.coins == coins - price, page)
    before = guest.character.coins, guest.room_until
    page = play("When must I give the key back?", "talk", target=host.id)
    check("the actual booking inquiry reads this guest's checkout without making another purchase",
          trade_narration.room_deadline(before[1], scene.minutes) in page
          and (guest.character.coins, guest.room_until) == before, page)

    page = play("I walk to the trading square.", "move", destination="trading_square")
    check("another material action survives a spurious booking topic",
          guest.location == "trading_square" and (guest.character.coins, guest.room_until) == before, page)
finally:
    game.close()

for case, focus, meaning, approved in (
    ("paid_question", "Did I pay you for the room already?", "The guest asks whether a room is paid for.", False),
    ("contingent", "If the loft is quiet, I might take it.", "The guest considers a conditional purchase.", False),
    ("order", "I pay for tonight's room.", "The guest pays for a room now.", True),
    ("sit", "I sit beside the silverleaf.", "The guest sits beside the herb.", False),
    ("lift", "I pick up the silverleaf.", "The guest picks up the herb.", True),
):
    game = simlib.campaign("agreement_mixed_" + case + "_c156_test", seed=8, minutes=660, location="tilted_plough")
    try:
        scene = game.scene
        scene.enter("tilted_plough")
        guest = scene.player_of(scene.acting)
        host = next(n for n in scene.present if n.role == "innkeeper")
        room = next(w for w in scene.wares_of(host) if w.kind == "room")
        price, coins = scene.quote_ware(host, room).price, guest.character.coins
        state = game.store.load_place(guest.location)
        herb = inventory.make_good("silverleaf")
        inventory.leave_on_ground(state, herb, scene.minutes)
        game.store.save_place(state)
        first = "When is my checkout?"
        whole = first + " " + focus
        lifting = case in {"sit", "lift"}
        material = (dict(kind="pick_up", item=herb.name, topic="ordinary") if lifting
                    else dict(kind="buy", ware=room.id, topic="booking", target=host.id))
        steps = [dict(kind="talk", purpose="ordinary", topic="booking", target=host.id, source=first),
                 dict(**material, purpose="ordinary", source=focus)]
        stub.a_AgreementPlan = lambda *_: {"actions": steps}
        seen = []
        def reading(request, _):
            seen.append(("meaning", request, operation.current()))
            return {"meaning": meaning}

        def compared(request, _):
            seen.append(("comparison", request, operation.current()))
            return {"matches": approved, "reason": meaning}

        stub.a_AuditMeaning, stub.a_AuditVerdict = reading, compared
        shown.clear()
        scene.play(whole)
        guest = game.store.load_player(scene.acting)
        check(case + " compares the individual transfer in context before any operation",
              len(seen) >= 2 and all(whole in request and focus in request and op is None for _, request, op in seen)
              and meaning in seen[1][1], seen)
        check(case + " keeps the independent booking inquiry",
              any(kind == "note" and "None" in line for kind, line in shown), shown)
        if lifting:
            ground = game.store.load_place(guest.location).ground
            check(case + " moves the actual ground item only on the confirmed reading",
                  any(row["item"]["uid"] == herb.uid for row in ground) != approved
                  and sum(item.quantity for item in guest.character.inventory if item.good == herb.good) == int(approved),
                  (ground, shown))
        else:
            check(case + " charges and grants a stay only on the confirmed reading",
                  guest.character.coins == coins - (price if approved else 0)
                  and (guest.room == guest.location and guest.room_until > scene.minutes) == approved, shown)
            if case == "paid_question":
                check("both factual questions receive the guest's actual booking record",
                      sum(kind == "note" and "None" in line for kind, line in shown) == 2, shown)
    finally:
        game.close()

sys.exit(bool(failed))
