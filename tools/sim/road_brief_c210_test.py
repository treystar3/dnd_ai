"""The narrator's brief states a road need's status by the holder's label, in its VISIBLE block, never in the event (c210 fix 4).

On another need and holder than the beam: the snapped axle that traps a carter, held by a farmer, so any "traveler" in a brief is
hard-coded. Each arm is played through a Look with the need pending, a ruled attempt that fails, a reopen, a ruling that works
without settling, the relief and a Look after it, and a reopen once relieved; every narrate request is read. A pending need is told
alike in both arms (the arrival scenery and the holder's doing); a status line comes only once it is helped."""
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
# The controlled fixture sets the trial's switches before the game's config is read; keep it the first import.
from tools.sim import road_rescue_c210_test as controlled  # noqa: E402
from tools.sim import road_holder_c210_test as axle  # noqa: E402
import simlib  # noqa: E402

LOOK = controlled.LOOK
ARRIVAL = "A cart lies tipped on a snapped axle with someone caught beneath it."
MARKS = ("CURRENT ROAD STATE", "The road recorded help", "The road still records", "has been helped", "no confirmed resolution",
         "Earlier need (past only)", "At arrival the need was")
WORKS = "The axle comes up off the leg."
AXLE_PART = [dict(kind="feature", name="snapped axle", what="The cart's broken axle.", where="under the tipped cart")]
JACK_PART = [dict(kind="feature", name="wagon jack", what="A jack wedged under the cart's bed.", where="under the tipped cart")]
FAILS = []
EVENTS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


class BriefModel(axle.AxleModel):
    relieve = False
    yes = False                 # a plain yes, no roll and no condition removed

    def a_Narration(self, request, args):
        return simlib.Stub.a_Narration(self, request, args)         # plain stand-in passages: nothing scripted names anyone

    def a_ActRuling(self, request, args):
        result = super().a_ActRuling(request, args)
        result["works"] = WORKS
        if self.yes:
            result.update(sense="yes", stakes=dict(check="", hard=""))
        elif self.relieve and self.condition and self.condition in request:
            result["remove_condition"] = self.condition
        return result


def block(prompt, head, stop):
    return prompt.partition(head)[2].partition(stop)[0]


def requests(calls):
    return ["\n".join(m["content"] for m in c["messages"] if m["role"] == "user") for c in calls if c["task"] == "narrate"]


def status_line(arm, label):
    """The one status line once the need is helped: relieved by a certified attempt (conditions) or settled (native)."""
    from engine.names import cap_first
    if arm:
        return f"{cap_first(label)} has been helped. The earlier need is resolved. Earlier need (past only): {axle.NEED}"
    return (f"The road recorded help for {label}. The earlier need itself has no confirmed resolution. At arrival the need was: "
            f"{axle.NEED} The scene at arrival (past only): {ARRIVAL}")


def read(where, calls, arm, label, *, helped, events):
    """Every narrate request of one step, against the arm's and state's brief."""
    from engine import roads
    asked = requests(calls)
    check(bool(asked), f"{where}: the narrator was asked ({len(asked)} requests)")
    check(bool(events) and all(out == inn for inn, out in events),
          f"{where}: the event leaves the road's brief as it went in ({[out[len(inn):] for inn, out in events if out != inn]})")
    held = roads.R["aid_doing"].format(need=axle.NEED)
    for i, request in enumerate(asked):
        at = f"{where} narrate {i}"
        visible = [line[4:] for line in block(request, "VISIBLE:\n", "\nPEOPLE HERE").splitlines() if line.startswith("  - ")]
        people = block(request, "PEOPLE HERE", "\nWHO IS WHO")
        event = block(request, "GAME EVENT: ", "\nRECENT NARRATION:")
        check("CURRENT ROAD STATE" not in request, f"{at}: no CURRENT ROAD STATE header")
        check(not any(m in event for m in MARKS), f"{at}: the GAME EVENT carries no road status: {event[-160:]!r}")
        check("traveler" not in request.casefold(), f"{at}: no \"traveler\" anywhere in the request")
        if not helped:
            check(any(line.startswith(f"  - {label}:") and line.endswith(f"Right now: {held}") for line in people.splitlines()),
                  f"{at}: PEOPLE HERE shows {label} doing the pending need")
        if not helped:
            # (round two) Pending is told the same way in both arms: the arrival scenery and the holder's doing, nothing as past.
            check(ARRIVAL in visible, f"{at}: the arrival scenery stays in VISIBLE while the need is pending: {visible}")
            check(not any(m in request for m in MARKS) and "past only" not in request,
                  f"{at}: no status line and nothing told as past while the need is pending")
            continue
        want = status_line(arm, label)
        check(want in visible, f"{at}: VISIBLE holds the status line {want!r}: {visible}")
        check(ARRIVAL not in visible, f"{at}: the arrival scenery is no longer a VISIBLE line of its own")
        check(sum(m in request for m in MARKS[1:3]) == (0 if arm else 1), f"{at}: one status line, only in VISIBLE")
        check(request.count(want) == 1, f"{at}: the status line appears once")
    if asked:
        print(f"  {where} VISIBLE:\n" + block(asked[0], "VISIBLE:\n", "\nPEOPLE HERE"))


def reopen(game, stub):
    stub.exchanges.clear()
    EVENTS.clear()
    _, shown = game.scene.store.load_story()
    if shown:
        game.scene.store.save_story(game.scene.recent_narration, {})    # a save closed with nothing shown: the opening narrates
    game.reopen(opening=True)
    return list(stub.exchanges)


def works_unsettled(game, stub, shown, arm, who, label):
    """On record, not fixed: a ruling that works without settling the aid (no road option selected). The event and the scene can
    disagree here, and the engine does not judge the ruling's prose; only what the brief then holds is asserted."""
    from engine import roads
    where = ("conditions" if arm else "native") + " works, unsettled"
    words = "I brace the cart with my pack and pry at the broken axle."
    needs, relieve = axle.AxleModel.needs, BriefModel.relieve
    axle.AxleModel.needs, BriefModel.relieve, BriefModel.yes = [JACK_PART], False, arm
    EVENTS.clear()
    try:
        turn = controlled.play(game, stub, shown, "brief_works", words, dict(kind="other", target=who, summary=words), "success")
    finally:
        axle.AxleModel.needs, BriefModel.relieve, BriefModel.yes = needs, relieve, False
    asked = requests(turn["calls"])
    request = asked[-1] if asked else ""
    visible = [line[4:] for line in block(request, "VISIBLE:\n", "\nPEOPLE HERE").splitlines() if line.startswith("  - ")]
    people = block(request, "PEOPLE HERE", "\nWHO IS WHO").splitlines()
    event = block(request, "GAME EVENT: ", "\nRECENT NARRATION:")
    held = roads.R["aid_doing"].format(need=axle.NEED)
    rolled = [r["degree"] for r in turn["rolls"]]
    check(turn["tasks"].get("act_ruling") == 1 and (not rolled if arm else len(rolled) == 1 and "success" in rolled[0]) and not turn["after"]["aid"].get("helped")
          and not (turn["after"]["aid"].get("condition") or {}).get("removed"),
          f"{where}: ruled ({turn['tasks']}, dice {rolled}), the aid is not helped {[x['text'][:90] for x in turn['page']]}")
    check(event.startswith("THE GAME HAS DECIDED: ") and "FAILS" not in event,
          f"{where}: the event tells the ruling's outcome, not a failure: {event[:240]!r}")
    check(ARRIVAL in visible and not any(m in request for m in MARKS), f"{where}: the arrival scenery stays, no status line: {visible}")
    check(any(line.startswith(f"  - {label}:") and line.endswith(f"Right now: {held}") for line in people),
          f"{where}: PEOPLE HERE still shows {label} doing the pending need")
    check(bool(EVENTS) and all(out == inn for inn, out in EVENTS), f"{where}: the event leaves the road's brief as it went in")
    print(f"  {where} VISIBLE:\n" + block(request, "VISIBLE:\n", "\nPEOPLE HERE"))


def arm_case(arm):
    from engine import road_rescue
    from scenes import road_reading
    where = "conditions" if arm else "native"
    # The ruling offers the condition (conditions) or a part of the place to work on (native), as the beam's scripted ruling does.
    axle.AxleModel.needs = [[]] if arm else [AXLE_PART]
    BriefModel.relieve, BriefModel.yes = arm, False
    real = road_reading.narrator_scene

    def scene(ws, actor_id, place, event):
        out = real(ws, actor_id, place, event)
        EVENTS.append((event, out[1]))
        return out
    with (patch.object(controlled, "RescueModel", BriefModel), patch.object(controlled, "NEED", axle.NEED),
          patch.object(controlled, "TITLE", axle.TITLE), patch.object(road_reading, "narrator_scene", scene),
          controlled.open_stop(arm, "brief") as (game, stub, shown)):
        ws = game.scene
        who = controlled.state(game)["aid"]["who"]
        label = road_rescue.holder_label(ws, ws.acting, road_rescue.option(ws, ws.acting))
        check(label and "traveler" not in label and "carter" not in label, f"{where}: the holder is {label!r}")
        check(ws.world.places[ws.player_of(ws.acting).location].visible == [ARRIVAL], f"{where}: the stop's arrival scenery")

        EVENTS.clear()
        turn = controlled.play(game, stub, shown, "brief_look", LOOK, dict(kind="look", summary=LOOK))
        read(f"{where} look, pending", turn["calls"], arm, label, helped=False, events=list(EVENTS))

        EVENTS.clear()
        step = dict(kind="other", target=who, road_option="attempt_aid", road_method="unusual", summary=axle.METHOD,
                    method_source=axle.METHOD)
        turn = controlled.play(game, stub, shown, "brief_fail", axle.METHOD, step, "failure")
        check(turn["tasks"].get("act_ruling") == 1 and turn["rolls"] and turn["rolls"][0]["degree"] == "failure"
              and not turn["after"]["aid"].get("helped"),
              f"{where}: the ruled attempt fails ({turn['tasks']}, {turn['rolls']}, {[x['text'][:80] for x in turn['page']]})")
        read(f"{where} failed attempt", turn["calls"], arm, label, helped=False, events=list(EVENTS))

        calls = reopen(game, stub)
        read(f"{where} reopen, pending", calls, arm, label, helped=False, events=list(EVENTS))

        works_unsettled(game, stub, shown, arm, who, label)

        EVENTS.clear()
        if arm:
            words = "I set my back to the cart and lift it until the carter's leg slides out."
            step = dict(kind="other", target=who, road_option="attempt_aid", road_method="unusual", summary=words,
                        method_source=words)
            turn = controlled.play(game, stub, shown, "brief_relieve", words, step, "success")
            check(bool(turn["after"]["aid"].get("helped")) and turn["after"]["aid"]["condition"].get("removed")
                  and "The attempt relieved the need." in controlled.messages(turn, "narrate"),
                  f"{where}: a ruled attempt relieves the need and is narrated ({turn['tasks']})")
            read(f"{where} relieving attempt", turn["calls"], arm, label, helped=True, events=list(EVENTS))
        else:
            words = f"I help {label}."
            turn = controlled.play(game, stub, shown, "brief_help", words, dict(kind="other", target=who, summary=words), "success")
            check(bool(turn["after"]["aid"].get("helped")) and not turn["tasks"].get("narrate"),
                  f"{where}: plain help settles with no passage of its own ({turn['tasks']})")
        EVENTS.clear()
        turn = controlled.play(game, stub, shown, "brief_look_after", LOOK, dict(kind="look", summary=LOOK))
        read(f"{where} look, relieved", turn["calls"], arm, label, helped=True, events=list(EVENTS))

        calls = reopen(game, stub)
        read(f"{where} reopen, relieved", calls, arm, label, helped=True, events=list(EVENTS))

        # A holder this character's scene cannot name gets no line, never a stand-in word for them.
        ws = game.scene
        with patch.object(road_rescue, "holder_label", lambda *args: ""):
            got, event = real(ws, ws.acting, ws.place, "THE EVENT")
        check(event == "THE EVENT" and ARRIVAL not in got.visible and not any(m in " ".join(got.visible) for m in MARKS),
              f"{where}: no label, no status line: {got.visible}")


def main():
    controlled.verify_profile()
    axle.AxleModel.role = axle.role_here()
    controlled.prepare()
    for arm in (False, True):
        arm_case(arm)
    print("FAIL" if FAILS else "PASS", len(FAILS), "failed" if FAILS else "")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
