"""(c180) Reactions and narrator checks follow the acting character when two scenes share a campaign."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import actor, domain_events, phantoms, purse, regard
from scenes.world import WorldScene


def run():
    reader = simlib.Stub("warrior", 8)
    seen = []
    def roster(scene):
        seen.append(scene.acting)
        return ["wolf"] if scene.acting == "player" else ["bat"]

    with simlib.install(reader), patch.object(WorldScene, "creatures_here", roster):
        game = simlib.campaign("actor_reactions_c180", seed=8, minutes=120, location="tilted_plough")
        try:
            host = game.scene
            host.enter("tilted_plough")
            seller = next(n for n in host.present if n.role == "innkeeper")
            regard.meet(seller, host.acting, host.minutes)
            game.store.save_npc(seller)
            host.partner = seller
            guest = host.player_of(host.acting).model_copy(deep=True)
            guest.character.id, guest.location = "lys", "watch_tower"
            guest.party = [{"id": "guest-hire", "name": "Martin", "role": "fighter", "active": True, "permanent": True}]
            game.store.save_player(guest, "lys")
            away = game.session.scene(game.catalog, guest)
            before = host.player_of(host.acting).character.coins
            heard = []
            game.session.bus.subscribe(domain_events.Traded, lambda e: heard.append((e.actor, e.target)))
            reader.plan = [dict(kind="buy", ware="wine", target=seller.id)]
            simlib.quiet_console()
            host.play("I buy a jar of wine.")
            assert host.stood is True and heard == [(host.acting, seller.id)], (host.stood, heard, host.last_failure)
            for scene, creature in ((host, "wolf"), (away, "bat"), (host, "wolf")):
                with actor.bind(scene.actor):
                    scene._purse_at = 0
                    assert purse.reading() == scene.purse_moved(), scene.acting
                    scene._purse_at = None
                    assert phantoms.found("narrate", f"A {creature} circles.", "").casefold() == creature
                    assert seen[-1] == scene.acting
            def guest_reading():
                with actor.bind(away.actor):
                    return purse.reading()
            with actor.bind(host.actor):
                assert purse.held((7, 19), guest_reading) is None, "another actor inherited the host's prepared purse facts"
            with actor.bind(actor.ActorContext(player=guest)):
                try:
                    game.session.acting_scene()
                except RuntimeError:
                    pass
                else:
                    raise AssertionError("An unattached actor obtained the host's scene")
            away.party_service.set_mode("hold")
            change = game.session.bus.recent[-1]
            assert (change.kind, change.actor) == ("party_mode", "lys"), change
            store = game.reopen(opening=False).store
            assert store.load_player(host.acting).character.coins == before - 25
            assert store.load_player("lys").character.coins == before
            records = store.journal_tail(5, kind="trade")
            assert [(r["actor"], r["target"]) for r in records] == [(host.acting, seller.id)], records
            remembered = store.load_npc(seller.id).memories
            assert any(m.subject == host.acting and m.about.startswith("deed:trade") for m in remembered)
            assert not any(m.subject == "lys" and m.about.startswith("deed:trade") for m in remembered)
            print("PASS shared campaign reactions and narration facts follow the acting character")
        finally:
            game.close()


if __name__ == "__main__":
    run()
