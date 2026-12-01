"""(c175) Five characters share a campaign while each keeps their own addressed deeds after reopening."""
import sys
sys.path.insert(0, ".")

import simlib
from engine import regard


def town_questions():
    reader = simlib.Stub("warrior", 63)
    with simlib.install(reader):
        game = simlib.campaign("deed_history_c175", seed=63, minutes=138, location="trading_square")
        try:
            scene = game.scene
            scene.enter("trading_square")
            speakers = [next(n for n in scene.present if n.role == role) for role in ("baker", "chandler")]
            for npc in speakers:
                rel = regard.meet(npc, scene.acting, scene.minutes)
                rel.name_known = True
                scene.store.save_npc(npc)
            simlib.quiet_console()
            words = "Were you here at dawn?"
            reader.plan = [dict(kind="talk", target=n.id, speech=words) for n in speakers]
            scene.play(f'I ask {speakers[0].name}, "{words}" Then I ask {speakers[1].name}, "{words}"')
            talks = [op for op in scene.line_ops if op.kind == "action:talk"]
            assert len(talks) == 2, f"Expected two separate people to be asked. Saw {len(talks)} talks."
            who, submission = scene.acting, talks[0].steps
            submissions = {who: submission}
            balances = {who: scene.player_of(who).character.coins}
            seats = {}
            for name, place in (("lys", "watch_tower"), ("ben", "tilted_plough"), ("maud", "trading_square"), ("eda", "watch_tower")):
                other = scene.player_of(who).model_copy(deep=True)
                other.character.id = name
                other.character.coins = 71 + len(seats)
                balances[name] = other.character.coins
                other.location = place
                game.store.save_player(other, name)
                seats[name] = game.session.scene(game.catalog, other)
            reader.plan = [dict(kind="look")]
            for name, seat in seats.items():
                seat.play("I look around.")
                submissions[name] = next(op.steps for op in seat.line_ops if op.kind == "action:look")
            store = game.reopen(opening=False).store
            rows = store.deeds_for(who, submission)
            assert [(r["occurrence"], r["intent"]["target"], r["fate"], r["operations"][-1]) for r in rows] == [
                (i, n.id, "committed", op.id) for i, (n, op) in enumerate(zip(speakers, talks), 1)]
            for viewer in submissions:
                assert store.load_player(viewer).character.coins == balances[viewer]
                for author, number in submissions.items():
                    view = store.deeds_for(viewer, number)
                    if viewer == author:
                        assert view and all(row["actor"] == viewer for row in view)
                        if author in seats:
                            assert [r["kind"] for r in view] == ["look"]
                    else:
                        assert view == [], (viewer, author, view)
            print("PASS two addressed witnesses and five separate character histories after reopening")
        finally:
            game.close()


def unaffordable():
    reader = simlib.Stub("warrior", 8)
    with simlib.install(reader):
        game = simlib.campaign("unaffordable_c175", seed=8, minutes=120, location="tilted_plough")
        try:
            scene = game.scene
            scene.enter("tilted_plough")
            seller = next(n for n in scene.present if n.role == "innkeeper")
            regard.meet(seller, scene.acting, scene.minutes)
            scene.store.save_npc(seller)
            scene.partner = seller
            customer = scene.player_of(scene.acting)
            customer.character.coins = 0
            scene.store.save_player(customer)
            reader.plan = [dict(kind="buy", ware="wine", target=seller.id)]
            scene.play("I buy a jar of wine.")
            op = next(op for op in scene.line_ops if op.kind == "action:buy")
            who = scene.acting
            store = game.reopen(opening=False).store
            row, = store.deeds_for(who, op.steps)
            assert row["fate"] == "refused" and row["reason"] and not op.did, row
            refusal = next(r for r in op.rows if r["kind"] == "refused")
            assert refusal.get("visible_to") == [f"character:{who}"], refusal
            assert store.load_player(who).character.coins == 0
            print("PASS an unaffordable purchase stays refused after reopening")
        finally:
            game.close()


if __name__ == "__main__":
    town_questions()
    unaffordable()
