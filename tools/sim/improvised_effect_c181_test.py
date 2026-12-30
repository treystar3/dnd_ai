"""(c181) An improvised act changes the world only by the changes its ruling names: words that sound like barring a way or raising an
alarm never close the gate, spread news or leave a mark, and nothing is asked of the player (f1174)."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import act, features, objects, pulse, targets


def check_case(name, text, summary, works, *, tells="", fails=False, unsettled=False, move=False):
    reader = simlib.Stub("warrior", 43)
    reader.plan = [dict(kind="other", summary=summary)] + ([dict(kind="move", destination="watch_tower", summary="walk to the watch tower")] if move else [])
    reader.act_ruling = dict(sense="cost", stakes={"check": "strength", "hard": "fair"}, works=works, fail="time_lost")
    with simlib.install(reader), closing(simlib.campaign("improvised_effect_c181_" + name, seed=43, minutes=600, location="trading_square")) as g:
        shown = simlib.quiet_console()
        ws = g.scene
        ws.enter("trading_square")
        ws.store.save_world_state({**pulse.empty_state(ws.minutes), **(ws.store.load_world_state() or {})})
        place, minutes = ws.player_of(ws.acting).location, ws.minutes
        gate = features.register(ws, place, "the gate", "tunnel", "The stone entry into the yard.", "known", "authored")
        if fails:                                          # the ruling names the change, the die refuses it
            code = next(t.code for t in targets.targets_for(ws, ws.acting).rows if t.ref == gate.ref)
            reader.act_ruling["changes"] = [{"n": 1, "target": code, "becomes": "state", "state": "blocked", "because": "force"}]
        for thing in ("the bell", "my notebook"):
            objects.make(ws.store, place, thing, minute=ws.minutes)
        marks = list(ws.store.load_place(place).marks)
        with patch.object(ws, "narrate", wraps=ws.narrate) as narrate, patch("engine.checks.roll", return_value=("failure" if fails else "success", 1)) as die:
            ws.play(text)
        facts = " ".join(str(call.args[0]) for call in narrate.call_args_list)
        assert ws.stood and ws.ran == (["other", "move"] if move else ["other"]), (name, ws.ran)
        assert any(line == act.A["unsettled"] for _, line in shown) == unsettled, (name, shown)
        assert (unsettled and not move) == (ws.minutes == minutes), (name, "time", ws.minutes)
        assert (bool(facts) or unsettled) and tells in facts, (name, "a settled act was not told", facts)
        assert die.called or not fails, (name, "never rolled")
        assert works not in facts and not any(works in line for _, line in shown), (name, "the ruling's unchecked words were told", facts)
        assert not ws.store.load_question(ws.acting), (name, "a question was asked")
        ws = g.reopen(opening=False)
        assert features.open_now(ws.store.load_entity(gate.ref), ws.minutes)[0] and not pulse.closed_reason(ws.store, place, ws.minutes), name
        assert not any("signal was raised" in n["text"] for n in ws.store.load_world_state()["news"]), (name, "news")
        assert ws.store.load_place(place).marks == marks, (name, "a mark")
        assert (ws.player_of(ws.acting).location == "watch_tower") == move, name
    print("PASS", name)


if __name__ == "__main__":
    check_case("listen", "I put my ear against the courtyard gate.", "listen at the courtyard gate", "You can hear the horses on the other side.")
    check_case("inspect", "I count the dents in the bell.", "count the dents in the bell", "You count seven dents.",
               tells="attempt to count")
    check_case("negated", "I test the catch without barring the hatch.", "test the catch without barring the hatch", "The catch moves freely.",
               unsettled=True)
    check_case("different", "I inspect the hinges of the gate.", "bar the gate", "The hinges are sound.")
    check_case("barricade", "I bar the gate with the cart.", "bar the gate with the cart", "The cart bars the way.", unsettled=True)
    check_case("alarm", "I ring the bell.", "ring the bell", "The alarm rings out.", unsettled=True)
    check_case("rope", "I move the bell rope without ringing it.", "move the bell rope without ringing it", "The rope shifts silently.", unsettled=True)
    check_case("failed", "I bar the gate with the cart.", "bar the gate with the cart", "The cart bars the way.", fails=True, tells="FAILS")
    check_case("forgery", "I copy the date on the gate.", "copy the date on the gate", "The gate is barred.", unsettled=True)
    check_case("later_deed", "I touch the gate, then walk to the watch tower.", "touch the gate", "The gate is barred.", unsettled=True, move=True)
