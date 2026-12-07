"""(c202) A fresh ticket authorizes one site action on either screen. A story view only reads."""
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.typed import gameplay
from engine import arcs, checks
from quest_site_c202_test import start
from ui.gui.bridge import Bridge, is_view
from ui.gui.projection import game_command, public_receipts


def run():
    actions = ("#arc search", "#arc legwork")
    assert all(game_command(word) and gameplay(word) and not is_view(word) for word in actions), "quest actions must be admitted by the phone"
    assert game_command("#arc") and is_view("#arc")
    assert not any(game_command(word) or gameplay(word) for word in (
        "#arc shuffle", "#arc search later", "#arc legwork yes", "#arc search\n#debug"))
    assert not game_command("#debug") and not game_command("#quit")
    with simlib.install(simlib.Stub("warrior", 202)), closing(simlib.campaign(
            "quest_site_controls_c202", seed=202, location="parth")) as game:
        arc_id, node_id = start(game)
        ws = game.scene
        ws.enter("guild_house")
        simlib.quiet_console()
        ws.show_header = lambda: None
        def state():
            arc = next(row for row in game.store.load_arcs()["arcs"] if row["id"] == arc_id)
            node = arcs.node(arc, node_id)
            return (ws.minutes, node["attempts"], node["clue_given"], ws.player_of(ws.acting).character.coins)

        with closing(Bridge()) as bridge, bridge.campaign(game.name, ws.acting, outcomes=game.store.input_outcomes):
            bridge.pinned = None
            seat = bridge.desktop_seat
            phone = seat.grant()
            def admit(words, screen):
                with ThreadPoolExecutor(1) as pool:
                    reading = pool.submit(bridge.ask, main=True, character_id=ws.acting)
                    try:
                        with bridge.cv:
                            assert bridge.cv.wait_for(lambda: seat.state().prompt is not None, timeout=4)
                        ticket = seat.state()
                        if screen is seat.desktop:
                            assert bridge.submit(words, control=asdict(ticket), request_id=ticket.request_id)
                        else:
                            assert game_command(words) and seat.submit(screen, ticket, words, request_id=ticket.request_id)
                        return reading.result(4)
                    finally:
                        if not reading.done():
                            bridge.close()

            def submit(words, screen):
                accepted = admit(words, screen)
                before, header = ws.player_of(ws.acting).location, ws.header_key()
                ws.play(accepted)
                assert not ws.last_crash, ws.last_failure
                if words.startswith("#"):
                    assert ws.command_row(words, before, header)["view"] == is_view(words)
                    receipt = game.store.input_outcomes.get(ws.acting, accepted.request_id)
                    assert receipt["state"] == "complete" and any(op["kind"] == "command:" + words[1:] for op in receipt["operations"])
                    assert public_receipts([receipt], ws.acting)
                return accepted

            t0 = state()
            submit("#arc", seat.desktop)
            assert state() == t0
            with patch.object(checks, "roll", return_value=("failure", 99)):
                search = submit("#arc search", seat.desktop)
                after = state()
                assert after[:2] == (t0[0] + 60 * arcs.A["site"]["hours_per_try"], 1)
                assert seat.claim(phone, seat.state(), "read-on-phone")
                ws.play(search)
                assert state() == after
                for _ in range(arcs.A["max_attempts"] - 1):
                    submit("#arc search", phone)
            before = state()
            legwork = submit("#arc legwork", phone)
            question = game.store.load_question(ws.acting)
            assert state() == before and question["data"]["legwork"] and question["data"]["site"] == f"quest-site:{arc_id}:{node_id}"
            answer = submit("Yes.", phone)
            finished = state()
            assert finished[2] and finished[0] == before[0] + arcs.A["partial_cost_days"] * 1440
        ws = game.reopen(opening=False)
        for accepted in (search, legwork, answer):
            ws.play(accepted)
        assert state() == finished and not game.store.load_question(ws.acting)
    print("PASS exact desktop and phone quest commands, main-screen receipts and harmless retries after reopen")


if __name__ == "__main__":
    run()
