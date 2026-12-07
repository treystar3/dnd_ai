"""Using a private room checks this guest's booking before any time, purchase or dependent rest."""
import json
import sys
sys.path.insert(0, ".")

import config
import simlib
from engine import clock, inventory, pools
from scenes import trade_narration


stub = simlib.Stub("warrior", 8)
simlib.install(stub)
config.LODGING_AGREEMENTS = True
inventory.RULES["bind_typed_trades"] = False
shown = simlib.quiet_console()
bad = []


def check(label, condition, detail):
    print(("PASS " if condition else "FAIL ") + label)
    if not condition:
        bad.append(label)
        print(detail)


def play(scene, rows, site=None):
    text = " ".join(row["source"] for row in rows)
    def rest_site(request, _):
        frame = json.loads(request)
        assert frame == {"whole_input": text, "focus": rows[-1]["source"]}, frame
        return dict(site=site[0], place_words=site[1])

    stub.a_RestSite = rest_site
    stub.a_AgreementPlan = lambda *_: {"actions": [dict(purpose="ordinary", **row) for row in rows]}
    shown.clear()
    scene.play(text)
    return list(shown)


enter = dict(kind="move", destination="room", source="I go to sleep in my earned room")
time = dict(kind="wait", wait_until="dawn", source="until morning.")
for state in ("empty", "expired", "elsewhere", "current", "expired_before_answer"):
    game = simlib.campaign("lodging_room_use_" + state + "_c154_test", seed=8, minutes=660, location="tilted_plough")
    try:
        scene = game.scene
        scene.enter("tilted_plough")
        who = scene.acting
        guest = scene.player_of(who)
        if state != "empty":
            guest.room = "the_cinder_mug" if state == "elsewhere" else guest.location
            guest.room_until = scene.minutes if state == "expired" else scene.minutes + 1200
        guest.character.health = 1
        game.store.save_player(guest, who)
        coins, start = guest.character.coins, scene.minutes
        rows = play(scene, [enter, time])
        question = game.store.load_question()
        if state in ("current", "expired_before_answer"):
            check(state + " reaches the regular long-wait confirmation without spending time",
                  question and question["kind"] == "wait_long" and scene.minutes == start, rows)
            if state == "expired_before_answer":
                guest.room_until = start
                game.store.save_player(guest, who)
                scene = game.reopen()
            shown.clear()
            scene.play("Sleep.")
            guest = scene.player_of(who)
            if state == "current":
                check("confirmed sleep uses the guest's room, restores health and costs no coin",
                      scene.minutes == start + clock.minutes_until(start, "dawn")
                      and guest.character.health == pools.maximum(guest.character, "health")
                      and guest.character.coins == coins and any("slept in your room" in line for _, line in shown), shown)
            else:
                check("a saved sleep confirmation cannot use a booking that has since expired",
                      scene.minutes == start and ("note", trade_narration.room_receipt(start, start)) in shown, shown)
        else:
            answer = trade_narration.room_receipt(start, start) if state == "expired" else "None"
            check(state + " booking blocks the dependent sleep before a lookup, charge or long-wait question",
                  not question and scene.minutes == start and guest.character.coins == coins
                  and any(kind == "note" and answer in line for kind, line in rows)
                  and all(kind != "narrate" for kind, _ in rows), rows)
        if state == "empty":
            host = next(n.id for n in scene.present if n.role == "innkeeper")
            inquiry = dict(kind="talk", target=host, topic="booking", source="When is my checkout?")
            for prefix, focus, place in (([inquiry], "I sleep in my room for six hours.", "my room"),
                                          ([], "I sleep in the quarters set aside for me for six hours.",
                                           "the quarters set aside for me")):
                rows = play(scene, [*prefix, dict(kind="wait", wait_minutes=360, source=focus)], ("private", place))
                check("a missing destination still checks private access: " + focus,
                      scene.minutes == start and guest.character.coins == coins and not guest.room
                      and not game.store.load_question() and any("None" in line for _, line in rows)
                      and all(kind != "narrate" for kind, _ in rows), rows)
            outsider = guest.model_copy(deep=True)
            outsider.character.id, outsider.character.name = "visitor", "Quill"
            outsider.room, outsider.room_until = guest.location, scene.minutes + 1200
            game.store.save_player(outsider, "visitor")
            rows = play(scene, [dict(kind="wait", destination="room", wait_minutes=360,
                                     source="I sleep in my private quarters for six hours.")], ("private", "my private quarters"))
            check("a wait naming the room directly cannot use another guest's booking",
                  scene.minutes == start and any("None" in line for _, line in rows)
                  and game.store.load_player("visitor").room_until == start + 1200, rows)
            rows = play(scene, [dict(kind="move", destination="room", source="I try my room."),
                                dict(kind="wait", wait_minutes=20, source="I wait outside for twenty minutes.")],
                        ("elsewhere", "outside"))
            check("an independent outdoor wait still runs after an unavailable room",
                  scene.minutes == start + 20 and guest.character.coins == coins
                  and any("None" in line for _, line in rows), rows)
            before = scene.minutes
            rows = play(scene, [dict(kind="wait", source="I sleep by the hearth for six hours.", wait_minutes=360)],
                        ("elsewhere", "by the hearth"))
            check("ordinary overnight rest in the common area does not require a private room",
                  scene.minutes == before + 360 and any("You rested here." in line for _, line in rows), rows)
            rows = play(scene, [dict(kind="move", destination="trading_square", source="I walk to the trading square.")])
            check("ordinary travel from the inn still reaches its destination",
                  scene.player_of(who).location == "trading_square", rows)
    finally:
        game.close()

for site, span in (("private", 360), ("overrun", 60), ("elsewhere", 1200), ("confirmed_elsewhere", 1200), ("incorrect_private", 1200)):
    game = simlib.campaign("lodging_chosen_bed_" + site + "_c154_test", seed=8, minutes=1200, location="tilted_plough")
    try:
        scene = game.scene
        scene.enter("tilted_plough")
        guest = scene.player_of(scene.acting)
        start, coins = scene.minutes, guest.character.coins
        guest.room, guest.room_until = guest.location, start + span
        game.store.save_player(guest, scene.acting)
        briefs = []
        scene.narrate = lambda event, *a, **k: briefs.append(event)
        if site in {"private", "overrun"}:
            rows = play(scene, [dict(kind="wait", destination="room", wait_minutes=360,
                                     source="I sleep in my own room for six hours.")], ("private", "my own room"))
            if site == "private":
                check("a sleep ending exactly at checkout uses the bed the guest actually occupied",
                      scene.minutes == guest.room_until and guest.character.coins == coins
                      and any("slept in your room" in line for _, line in rows)
                      and any("in their own room" in brief for brief in briefs), (rows, briefs))
            else:
                check("a private stay stops at checkout and an hour left cannot buy a full night's recovery",
                      scene.minutes == start + span and guest.room_until == start + span
                      and ("note", trade_narration.room_receipt(start + span, start + span)) in rows
                      and not any("woke fully rested" in line for _, line in rows)
                      and any("1 hour" in brief and "private" in brief for brief in briefs), (rows, briefs))
        else:
            verb = "wait" if site == "confirmed_elsewhere" else "sleep"
            rows = play(scene, [dict(kind="wait", wait_minutes=360, destination="room" if site=="incorrect_private" else "",
                                     source=f"I {verb} by the common-room hearth for six hours.")],
                        ("elsewhere", "by the common-room hearth"))
            if site == "confirmed_elsewhere":
                check("the public wait requests the usual choice of sleeping or staying awake",
                      scene.minutes == start and (game.store.load_question() or {}).get("kind") == "wait_long", rows)
                scene = game.reopen()
                scene.narrate = lambda event, *a, **k: briefs.append(event)
                shown.clear()
                scene.play("Sleep.")
                rows = list(shown)
            check(site + ": a booked guest can choose the hearth without using their bed or losing the booking",
                  scene.minutes == start + 360 and guest.room_until == start + span and guest.character.coins == coins
                  and any("You rested here." in line for _, line in rows)
                  and not any("slept in your room" in line for _, line in rows)
                  and any("common-room hearth" in brief for brief in briefs)
                  and not any("no room" in brief or "in their own room" in brief for brief in briefs), (rows, briefs))
    finally:
        game.close()

sys.exit(bool(bad))
