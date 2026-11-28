"""The game's two quest views show the same actual inn jobs as the worker carries them through town."""
import sys
sys.path.insert(0, ".")

import config
import simlib
from ui import console

stub = simlib.Stub("warrior", 8)
simlib.install(stub)
config.LODGING_AGREEMENTS = True
game = simlib.campaign("lodging_panel_c154_test", seed=8, minutes=600, location="tilted_plough")
try:
    ws = game.scene
    ws.enter("tilted_plough")
    host = next(n for n in ws.present if n.role == "innkeeper")
    events = simlib.quiet_console()
    words = "I could sort the linen in exchange for a bed."
    stub.a_AgreementPlan = lambda *_: {"actions": [dict(kind="talk", purpose="offer", source=words,
        issuer=host.id, stance="own", task="sort the linen", performance="shift", reward="lodging", suitable=True)]}
    ws.play(words)
    events.clear()
    ws.play("#quests")
    shown = str(events)
    assert "sort the linen" in shown and "no contracts or requests" not in shown, shown
    panels = []
    console.put("panel", lambda name, payload: panels.append(payload) is None)
    ws.play("#quests")
    terms, = panels[-1]["agreements"]
    assert "sort the linen" in terms.lower() and "offered" in terms.lower() and "2 hours 30" in terms.lower()
    from scenes import lodging_agreement
    job, = lodging_agreement.candidates(ws, ws.acting)
    words = "I accept."
    stub.a_AgreementPlan = lambda *_: {"actions": [dict(kind="talk", purpose="accept", source=words,
        issuer=host.id, offer_ref=job["ref"], version=job["version"], stance="own")]}
    ws.play(words)
    guest = ws.player_of(ws.acting)
    guest.location = "trading_square"
    ws.store.save_player(guest)
    ws = game.reopen(opening=False)
    ws.play("#quests")
    active, = panels[-1]["agreements"]
    assert "taken" in active.lower() and "sort the linen" in active.lower() and "room" in active.lower()
    outsider = ws.player_of(ws.acting).model_copy(deep=True)
    outsider.character.id = "other"
    game.store.save_player(outsider, "other")
    ws.player = outsider
    ws.play("#quests")
    assert not panels[-1].get("agreements")
    print("PASS open and active work stays on its worker's quest page through travel and reopen")
finally:
    game.close()
