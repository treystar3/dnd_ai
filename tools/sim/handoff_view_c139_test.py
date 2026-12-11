"""(c139) A screen can reconstruct the game the character saw, beyond the short replay window."""
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from pathlib import Path
from threading import Barrier, Event
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
os.environ["MERAVIA_NO_SERVER"] = "1"

import simlib
from core.interrupts import Interrupt
from engine import actor, combat
from scenes.combat_scene import CombatScene
from storage import statehash
from ui import console
from ui.gui.bridge import Bridge
from ui.gui.handoff import AcceptedInput


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    print("ok   " + name, file=sys.__stdout__)


@contextmanager
def window(game, *, events=12, groups=12, hits=64):
    limits = {"replay_events": events, "story_groups": groups, "fight_hits": hits}
    with patch("ui.gui.phone_profile.policy", return_value=limits), closing(Bridge()) as bridge:
        scene = game.scene
        with bridge.campaign(game.name, scene.acting, outcomes=game.store.input_outcomes):
            bridge.install()
            try:
                yield bridge, bridge.desktop_seat, scene
            finally:
                bridge.uninstall()


def take(seat, screen=None):
    screen = screen or seat.grant()
    ticket = seat.claim(screen, seat.state(), "take-" + str(seat.state().generation))
    assert ticket is not None
    return screen, ticket


def story(rows):
    return "".join(row["event"]["text"] for row in rows if row["event"]["k"] in ("text", "echo"))


def privacy_and_groups():
    with closing(simlib.campaign("handoff_view_c139", seed=7)) as game, window(game, events=8, groups=3) as (b, seat, scene):
        nobody = actor.ActorContext(player=SimpleNamespace(character=SimpleNamespace(id="another")))
        mine = scene.actor
        with actor.bind(mine):
            console.narrate("The lamp burns above the bridge.\nThe boats below wait for dawn.")
            scene.show_header()
            scene.play("#inventory")
        desktop = [ev for _, ev in b.since(0, timeout=0)]
        status = next(ev for ev in desktop if ev["k"] == "status")
        screen, held = take(seat)
        read = lambda **kw: b.screen_view(screen, held, **kw)
        view = read()
        snap = view["snapshot"]
        check("a fresh screen gets a complete passage and the actually displayed inventory and status",
              "wait for dawn." in story(snap["story"]) and snap["panes"]["#inventory"][0]["k"] == "side_begin"
              and snap["panes"]["#inventory"][-1]["k"] == "side_end" and len(snap["panes"]["#inventory"]) > 2
              and snap["status"] == {k: v for k, v in status.items() if k not in ("screen", "debug")})
        check("desktop state and its global activity counter are absent from a parked or foreign screen",
              "desktop_cursor" not in view and b.screen_view(seat.desktop, held) == {"active": False}
              and b.screen_view(screen, None) == {"active": False})
        with actor.bind(mine):
            b.write("half a private desktop buffer")
            with actor.bind(nobody):
                console.narrate("Private second character passage.")
                with console.scope("#shop"):
                    console.panel("shop", {"who": "Private second shop"})
            with scene.received_input("#audit"):
                with console.scope("#audit"):
                    console.note("Private audit output")
                console.note("Private command closing output")
            scene.play("#audit")
        b.write("Private unbound process report\n")
        b.update_found({"source": "Private updater"})
        with actor.bind(mine):
            console.note("The public bell rings.")
        replay = read(after=view["cursor"])
        check("live and replay contain only this character's game output",
              "public bell" in story(replay["events"]) and "Private" not in str(replay) and replay == read(after=view["cursor"]))
        otherseat = b.seat("another")
        other_screen, other_held = take(otherseat)
        other = b.screen_view(other_screen, other_held)
        check("a non-default character sees just their passage and their completed pane",
              "second character" in story(other["snapshot"]["story"])
              and "Private second shop" in str(other["snapshot"]["panes"]) and "public bell" not in str(other)
              and "private desktop buffer" not in str(other) and b.screen_view(other_screen, held) == {"active": False})
        with actor.bind(mine):
            with console.scope("#inventory"):
                console.panel("inventory", {"label": "Unfinished pack"})
                middle = read()["snapshot"]["panes"]
            full = read()["snapshot"]["panes"]
            try:
                with console.scope("#inventory"):
                    console.panel("inventory", {"label": "Interrupted pack"})
                    raise RuntimeError("test interruption")
            except RuntimeError:
                pass
        check("pane groups replace their prior value only after a successful complete draw",
              "Unfinished pack" not in str(middle) and "Unfinished pack" in str(full)
              and read()["snapshot"]["panes"] == full)
        with actor.bind(mine):
            for n in range(4):
                console.note("Bell " + str(n))
            paragraphs = ["Passage part " + str(n) + "." for n in range(18)]
            console.narrate("\n".join(paragraphs))
        expired = read(after=view["cursor"])
        text = story(expired["snapshot"]["story"])
        check("eviction rebuilds the entire oversized passage plus recent groups without cutting a paragraph",
              expired["oldest"] > view["cursor"] and "Bell 0" not in text and "Bell 2" in text and "Bell 3" in text
              and all(p in text for p in paragraphs) and "Private" not in str(expired)
              and expired["oldest_anchor"] == expired["snapshot"]["story"][0]["id"])
        cursor = expired["cursor"]
        anchor = {"campaign_id": held.campaign_id, "character_id": held.character_id, "epoch": held.epoch, "event_id": cursor}
        check("a same-epoch cursor resumes and a different campaign, character, epoch or future cursor rebuilds",
              read(after=anchor)["snapshot"] is None and all(read(after={**anchor, key: value})["snapshot"] is not None
              for key, value in (("campaign_id", "old"), ("character_id", "old"), ("epoch", "old"), ("event_id", cursor + 4))))
        with actor.bind(mine):
            console.narrate("One new paragraph.\nTwo new paragraphs.")
        check("a cursor inside a passage cannot replay a torn passage", read(after=cursor + 1)["snapshot"] is not None)
        check("a parked desktop receives only a control notice and local administration",
              {ev["k"] for _, ev in b.since(0, timeout=0)} <= {"screen", "update"})


def watermark_and_prompt():
    with closing(simlib.campaign("handoff_race_c139", seed=5)) as game, window(game, events=128) as (b, seat, scene):
        phone, ticket = take(seat)
        with ThreadPoolExecutor(max_workers=2) as pool:
            def ask():
                with actor.bind(scene.actor):
                    return b.ask(main=True)
            waiting = pool.submit(ask)
            with b.cv:
                assert b.cv.wait_for(lambda: seat.state().prompt is not None, timeout=4)
            view = b.screen_view(phone, ticket)
            check("takeover carries the current engine prompt with its actual ticket and request ID",
                  view["prompt"]["main"] and view["prompt"]["control"] == view["control"]
                  and view["control"]["request_id"] == seat.state().request_id)
            assert seat.submit(phone, seat.state(), "I listen.", request_id=seat.state().request_id)
            line = waiting.result(timeout=4)
            admitted = b.screen_view(phone, ticket)
            check("admitted input appears immediately as a pending receipt, with no old prompt",
                  admitted["prompt"] is None and admitted["snapshot"]["outcomes"][0]["request_id"] == line.request_id)
            rendezvous = Barrier(2)
            def publish():
                rendezvous.wait(timeout=4)
                with actor.bind(scene.actor):
                    console.narrate("The summit comes into view.")
            work = pool.submit(publish)
            rendezvous.wait(timeout=4)
            first = b.screen_view(phone, ticket)
            work.result(timeout=4)
            delta = b.screen_view(phone, ticket, after=first["cursor"])
            check("a publish racing the snapshot is present exactly once across snapshot and replay",
                  (story(first["snapshot"]["story"]) + story(delta["events"])).count("summit comes into view.") == 1)
            sleeping = Event()
            original = b.cv.wait
            def waiting_on_view(timeout=None):
                sleeping.set()
                return original(timeout)
            with patch.object(b.cv, "wait", waiting_on_view):
                reader = pool.submit(b.screen_view, phone, seat.state(), after=delta["cursor"], timeout=4)
                assert sleeping.wait(3)
                desktop, reclaimed = take(seat, seat.desktop)
                check("a blocked read wakes parked without buffered data after a concurrent reclaim",
                      reader.result(timeout=3) == {"active": False})
            current = b.screen_view(desktop, reclaimed)
            check("reclaim supplies an atomic desktop cursor and invalidates the old generation",
                  current["desktop_cursor"] == b.next_id - 1 and b.screen_view(phone, ticket) == {"active": False})


def real_fight():
    with closing(simlib.campaign("handoff_fight_c139", seed=6, char_seed=3, location="parth")) as game, window(game, events=4) as (b, seat, scene):
        who = scene.acting
        scene.player_of(who).character.level = 8
        scene.enter("parth")
        wolf = scene.world.bestiary["wolf"]
        foes = [combat.fighter_from_creature(wolf, 3, "normal", f"e{i}", f"wolf {i + 1}") for i in range(2)]
        from llm.contracts import CombatIntent
        with actor.bind(scene.actor):
            fight = CombatScene.begin(scene, wolf, foes, "A pack of")
            scene.combat = fight
            for _ in range(40):
                if scene.combat is None:
                    break
                target = next(f for f in fight.fight.enemies() if f.hp > 0)
                fight.turn("I attack the wolf.", forced=CombatIntent(kind="attack", target=target.id))
        events = [ev for _, ev in b.since(0, timeout=0)]
        battles = [ev["data"] for ev in events if ev["k"] == "combat"]
        strikes = {h["id"]: h for event in battles for h in event["hits"]}
        screen, held = take(seat)
        restored = b.screen_view(screen, held, after=0)
        last = restored["snapshot"]["fight"]
        check("the continuous desktop witnessed a multi-round victory with worked blow details",
              battles[-1]["over"] == "victory" and any(ev["k"] == "combat_end" for ev in events)
              and len({hit["round"] for hit in strikes.values()}) >= 2 and any(h["steps"] or h["base"] for h in strikes.values()))
        check("after replay eviction, the final fight and every hit detail equal continuous play",
              restored["oldest"] > 0 and last["ended"] and last["omitted_hits"] == 0
              and last["data"] == {**battles[-1], "hits": list(strikes.values())})


def shop_offer(game):
    scene = game.scene
    scene.enter("trading_square")
    buyer = scene.player_of(scene.acting)
    buyer.character.coins = 500_000
    game.store.save_player(buyer)
    for npc in scene.present:
        simlib.view(npc).met = True
    seller, offer = next((s, w) for s in scene.shop_data()["sellers"] for w in s["wares"] if w["kind"] == "stock")
    return buyer, offer, f"#shopbuy stock {seller['id']} {offer['key']} {offer['price']}"


def lost_reply():
    with closing(simlib.campaign("handoff_payment_c139", seed=7, minutes=120, location="trading_square")) as game:
        scene, who = game.scene, game.scene.acting
        buyer, offer, line = shop_offer(game)
        uid = offer["key"]
        item_name = next(item.name for _, item, _ in scene.stock_here() if item.uid == uid)
        quantity = sum(item.quantity for item in buyer.character.inventory if item.name == item_name)
        receipts = game.store.input_outcomes
        assert receipts.reserve("another", "private-player-input", "I look.") == "accepted"
        assert receipts.reserve(who, "private-host-input", "#audit", local_only=True) == "accepted"
        assert receipts.finish(who, "private-host-input", "interrupted")
        assert receipts.reserve(who, "lost-payment", line) == "accepted"
        game.crash_after_commit("command:shopbuy")
        try:
            scene.play(AcceptedInput(line, "lost-payment", line))
        except Interrupt:
            pass
        else:
            raise AssertionError("purchase did not stop after commit")
        scene = game.reopen(opening=False)
        with window(game) as (b, seat, scene):
            with actor.bind(scene.actor):
                scene.open_world()
                scene.recover_unshown()
                scene.show_header()
                scene.play("#inventory")
            before = statehash.digest(game.store)
            phone, ticket = take(seat)
            snap = b.screen_view(phone, ticket)["snapshot"]
            row, = snap["outcomes"]
            deed = next(op for op in row["operations"] if op["kind"] == "command:shopbuy")
            buyer = scene.player_of(who).character
            check("a fresh destination discovers the interrupted purchase, item, payment, purse and pack",
                  row["state"] == "interrupted" and row["request_id"] == "lost-payment"
                  and deed["result_facts"]["bought"] == uid
                  and any(r["kind"] == "gained" and any(i.uid == r["item"] and i.name == item_name for i in buyer.inventory)
                          for r in deed["rows"])
                  and any(r["kind"] == "paid" and r["amount"] == offer["price"] for r in deed["rows"])
                  and buyer.coins == 500_000 - offer["price"] and item_name in str(snap["panes"]["#inventory"])
                  and sum(item.quantity for item in buyer.inventory if item.name == item_name) == quantity + 1
                  and snap["status"] is not None and "private-" not in str(snap))
            check("reading the result repeatedly spends no money and changes no world or dice state",
                  b.screen_view(phone, ticket)["snapshot"] == snap and statehash.digest(game.store) == before)
            other, other_ticket = take(b.seat("another"))
            other_rows = b.screen_view(other, other_ticket)["snapshot"]["outcomes"]
            check("a second character can recover their own interrupted input before any new prompt",
                  [row["request_id"] for row in other_rows] == ["private-player-input"] and other_rows[0]["state"] == "interrupted")


def live_payment():
    from threading import current_thread
    with closing(simlib.campaign("handoff_live_payment_c139", seed=7, minutes=120, location="trading_square")) as game:
        buyer, offer, line = shop_offer(game)
        with window(game, events=128) as (b, seat, scene), ThreadPoolExecutor() as pool:
            b.pinned = None
            owner = current_thread()
            committed, read_once, finished = Event(), Event(), Event()
            release = scene.release
            book = game.store.input_outcomes
            def on_owner(read):
                def inspect(*args, **kwargs):
                    assert current_thread() is owner, "a transport read consulted the game database"
                    return read(*args, **kwargs)
                return inspect
            def hold_narration(op, **kwargs):
                if op.kind == "command:shopbuy":
                    assert buyer.character.coins == 500_000 - offer["price"]
                    committed.set()
                    assert read_once.wait(5), "the fresh screen could not inspect an in-flight purchase"
                return release(op, **kwargs)
            def transport():
                with b.cv:
                    assert b.cv.wait_for(lambda: seat.at_main and seat.state().prompt is not None, timeout=5)
                sender = seat.state()
                assert seat.submit(seat.desktop, sender, line, request_id=sender.request_id)
                assert committed.wait(5)
                try:
                    phone, ticket = take(seat)
                    first = b.screen_view(phone, ticket)
                finally:
                    read_once.set()
                assert finished.wait(5)
                newer = b.screen_view(phone, ticket, after=first["cursor"])
                latest = b.screen_view(phone, ticket)
                return sender.request_id, first, newer, latest
            with patch.object(book, "recent", on_owner(book.recent)), patch.object(book, "get", on_owner(book.get)), \
                 patch.object(scene, "release", side_effect=hold_narration):
                destination = pool.submit(transport)
                try:
                    with actor.bind(scene.actor):
                        assert scene.play(b.ask(main=True))
                finally:
                    finished.set()
                request, running, delta, final = destination.result(timeout=6)
            row, = running["snapshot"]["outcomes"]
            check("while narration is paused a newly claimed screen sees the real committed payment and item",
                  row["request_id"] == request and row["state"] == "running" and running["prompt"] is None
                  and any(r["kind"] == "paid" and r["amount"] == offer["price"]
                          for op in row["operations"] for r in op["rows"])
                  and any(op["result_facts"].get("bought") == offer["key"] and r["kind"] == "gained"
                          and r["quantities"].get(r["item"]) == 1 for op in row["operations"] for r in op["rows"]))
            terminal, = final["snapshot"]["outcomes"]
            check("without a new ask or a reopen the screen receives the terminal receipt on its live cursor",
                  terminal["state"] == "complete" and terminal["request_id"] == request and final["prompt"] is None
                  and any(e["event"]["k"] == "outcomes" and terminal in e["event"]["data"] for e in delta["events"]))


def source_after_restart():
    from core.typed import gameplay
    with closing(simlib.campaign("handoff_origin_c139", seed=8)) as game:
        scene, who = game.scene, game.scene.acting
        scene.enter(scene.player_of(who).location)
        with window(game, groups=32) as (b, seat, scene):
            with actor.bind(scene.actor):
                console.out("private host startup line")
                with patch("scenes.training_actions.lesson_ask.read_request", side_effect=Interrupt("stop after the wait")):
                    try:
                        scene.offer_abilities(SimpleNamespace(label=lambda _: "Sable"), "training")
                    except Interrupt:
                        pass
                console.show_lessons([], 1)
            seat.open_prompt(True, False)
            with ThreadPoolExecutor() as pool:
                waiting = pool.submit(seat.read)
                ticket = seat.state()
                assert seat.submit(seat.desktop, ticket, "#pronoun she", request_id=ticket.request_id)
                line, request = waiting.result(timeout=3)
                seat.finish_prompt()
            scene.play(AcceptedInput(line, request, line))
            phone, held = take(seat)
            view = b.screen_view(phone, held)
            text = story(view["snapshot"]["story"])
            check("ordinary gameplay waits, plain lesson cards and typed desktop actions reach this character",
                  "considers what to teach you" in text and "LESSONS" in text and "People see you as" in text
                  and "private host startup" not in text and not gameplay(line, phone=True))
            assert game.store.input_outcomes.get(who, request)["local_only"] is False
        game.crash_after_commit("command:audit")
        try:
            scene.play("#audit")
        except Interrupt:
            pass
        else:
            raise AssertionError("the real audit did not stop at commit")
        game.reopen(opening=False)
        store = game.store
        pending = store.unshown()
        audit_id, audit = next((i, e) for i, e in pending.items() if e["kind"] == "command:audit")
        assert "Audit log" in str(audit["calls"]) and audit["local_only"]
        # (c139) Emulate an older unlabelled entry and an outstanding presentation for a second player in the same save.
        pending[audit_id].pop("local_only")
        pending["other-operation"] = {**audit, "actor": "another", "calls": [["note", ["Private second player"], {}]]}
        pending["old-operation"] = {"calls": [["note", ["Unowned legacy words"], {}]]}
        import json
        with store.exempt():
            store._put("presentation", json.dumps(pending))
        with window(game) as (b, seat, scene):
            with actor.bind(scene.actor):
                assert scene.recover_unshown()
                assert not scene.recover_unshown()
            legacy = str(b.since(0, timeout=0))
            phone, held = take(seat)
            view = b.screen_view(phone, held)["snapshot"]
            check("recovery identifies old local commands, unowned entries, and another player's outstanding telling",
                  "Audit log" in legacy and "Unowned legacy words" in legacy and "Private second player" not in legacy
                  and "Audit log" not in str(view) and "Unowned legacy" not in str(view)
                  and not view["story"] and set(store.unshown()) == {"other-operation"})
            check("a new screen discovers the real result of a desktop-only gameplay mutation",
                  any(op["kind"] == "command:pronoun" and "People see you" in op["result"]
                      for receipt in view["outcomes"] for op in receipt["operations"]))


def oversized_fight():
    with closing(simlib.campaign("handoff_long_fight_c139", seed=9)) as game, window(game, hits=3) as (b, seat, scene):
        phone, ticket = take(seat)
        crow = [{"id": f"fight-2-{n}", "round": 2, "steps": [n]} for n in range(1, 6)]
        with actor.bind(scene.actor):
            console.combat_state({"round": 2, "hits": crow})
            view = b.screen_view(phone, ticket)
            console.combat_state({"round": 2, "hits": crow})
            delta = b.screen_view(phone, ticket, after=view["cursor"])
            console.combat_state(None)
            ended = b.screen_view(phone, ticket)["snapshot"]["fight"]
        check("a repeatedly published overlong round keeps the first and newest blows with one bounded gap",
              view["max_hits"] == 3 and ended["ended"] and ended["data"]["hits"] == [crow[0], *crow[-2:]]
              and ended["omitted_hits"] == 2 and delta["events"][0]["event"]["omitted_hits"] == 2
              and delta["events"][0]["event"]["data"]["hits"] == ended["data"]["hits"])


with simlib.install(simlib.Stub("warrior", 3)):
    privacy_and_groups()
    watermark_and_prompt()
    real_fight()
    lost_reply()
    live_payment()
    source_after_restart()
    oversized_fight()
print("ALL PASS", file=sys.__stdout__)
