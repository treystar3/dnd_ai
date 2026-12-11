"""(c138) A newly opened campaign can account for an accepted input whose reply was lost."""
import os
import json
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

os.environ["MERAVIA_NO_SERVER"] = "1"

import simlib
from core.interrupts import Interrupt
from engine import checks, operation, purse, refusals
from engine.session import CampaignSession
from llm.gateway import LLMError
from storage import statehash
from storage.campaign import CampaignStore, DB_NAME
from ui.gui.bridge import Bridge

stub = simlib.Stub("warrior", 3)
simlib.install(stub)
simlib.quiet_console()


def check(description, result):
    if not result:
        raise AssertionError(description)
    print("ok   " + description, file=sys.__stdout__)


def lost_before_play():
    name = "c138_lost_before_play"
    text = "I inspect the door"
    with closing(CampaignStore.open_or_create(name)) as store:
        before = statehash.digest(store)
        receipts = store.input_outcomes
        check("no request exists before it is accepted", receipts.get("traveler", "lost-request") is None)
        check("one request reserves the character", receipts.reserve("traveler", "lost-request", text) == "accepted")
        check("a second input waits for this character", receipts.reserve("traveler", "later", "Look up") == "busy")
        check("an exact retry and a conflicting payload have different outcomes",
              receipts.reserve("traveler", "lost-request", text) == "duplicate" and
              receipts.reserve("traveler", "lost-request", "Open it") == "conflict")
        with closing(CampaignStore.open_or_create(name)) as reader:
            check("opening a second handle cannot interrupt the game owner's live request",
                  reader.input_outcomes.get("traveler", "lost-request")["state"] == "reserved")
        check("reserving input moves no dice or game state", statehash.digest(store) == before)
    with closing(CampaignSession.open(name)) as reopened:
        receipts = reopened.store.input_outcomes
        rows = receipts.recent("traveler")
        check("a fresh destination finds the interrupted request without its old tab or request id",
              len(rows) == 1 and rows[0]["request_id"] == "lost-request" and rows[0]["state"] == "interrupted"
              and not rows[0]["operations"])
        check("a different character does not see the request", not receipts.recent("someone-else"))
        check("a recovered input cannot be restarted", not receipts.start("traveler", "lost-request", text))
        check("recovery changes no game state", statehash.digest(reopened.store) == before)


def competing_host():
    name = "c138_live_host"
    child = """
from engine.session import CampaignSession
from storage.campaign import SaveRefused
import sys
try:
    session = CampaignSession.open(sys.argv[1])
except SaveRefused:
    print("refused")
else:
    session.close()
    print("opened")
"""
    with closing(CampaignSession.open(name)) as session:
        book = session.store.input_outcomes
        book.reserve("traveler", "live", "Walk")
        for state in ("reserved", "running"):
            result = subprocess.run([sys.executable, "-c", child, name], capture_output=True, text=True, timeout=15)
            check("a second game process cannot open a live campaign with a " + state + " input",
                  result.returncode == 0 and result.stdout.strip() == "refused" and
                  book.get("traveler", "live")["state"] == state)
            if state == "reserved":
                check("the original game owner can still start the input", book.start("traveler", "live", "Walk"))
        check("the game owner flushes its WAL before acknowledging a reservation",
              session.store._db.execute("PRAGMA synchronous").fetchone()[0] == 2)
    with closing(CampaignSession.open(name)) as next_host:
        row = next_host.store.input_outcomes.get("traveler", "live")
        check("after the original owner closes, its successor reconciles the unfinished request",
              row["state"] == "interrupted" and not row["operations"])


def dead_host():
    name = "c138_host_died"
    child = """
import json, os, sys, simlib
from core.interrupts import Interrupt
from ui.gui.handoff import AcceptedInput
simlib.install(simlib.Stub("warrior", 3))
simlib.quiet_console()
game = simlib.campaign(sys.argv[1], seed=4, minutes=120, location="trading_square")
scene = game.scene
scene.enter("trading_square")
slot, item = next(iter(scene.player_of(scene.acting).character.equipment.items()))
command = "#gearunequip " + slot
assert game.store.input_outcomes.reserve(scene.acting, "lost", command) == "accepted"
print(json.dumps([scene.acting, slot, item.uid]), file=sys.__stdout__, flush=True)
game.crash_after_commit("command:gearunequip")
try:
    scene.play(AcceptedInput(command, "lost", command))
except Interrupt:
    os._exit(73)
"""
    stopped = subprocess.run([sys.executable, "-c", child, name], cwd=Path(__file__).resolve().parents[2],
                             capture_output=True, text=True, timeout=20)
    check("a separate host process dies after a real operation commits and before closing its session", stopped.returncode == 73)
    who, slot, uid = json.loads(stopped.stdout.strip().splitlines()[-1])
    with closing(simlib.campaign(name, fresh=False)) as game:
        row = game.store.input_outcomes.get(who, "lost")
        char = game.scene.player_of(who).character
        check("process death releases the host lock and preserves the interrupted operation and its equipment change",
              row["state"] == "interrupted" and [op["kind"] for op in row["operations"]] == ["command:gearunequip"] and
              slot not in char.equipment and any(item.uid == uid for item in char.inventory))


def admitted(game, text, *, stale_request=None):
    who = game.scene.acting
    bridge = Bridge()
    bridge.pinned = None
    try:
        with bridge.campaign(game.name, who, outcomes=game.store.input_outcomes):
            seat = bridge.seat(who)

            def send():
                deadline = time.monotonic() + 5
                try:
                    while time.monotonic() < deadline:
                        ticket = seat.state()
                        if ticket.prompt is not None:
                            if stale_request is not None:
                                check("an expired request cannot be relabeled with a fresh prompt",
                                      not bridge.submit(text, control=asdict(ticket), request_id=stale_request))
                            check("a malformed request cannot spend the prompt",
                                  not bridge.submit(text, control=asdict(ticket), request_id={}))
                            accepted = bridge.submit(text, control=asdict(ticket), request_id=ticket.request_id)
                            if not accepted:
                                raise AssertionError("current input was refused")
                            return ticket.request_id
                        time.sleep(0.002)
                    raise AssertionError("the game never opened a prompt")
                except BaseException:
                    bridge.close()
                    raise

            with ThreadPoolExecutor(max_workers=1) as pool:
                posting = pool.submit(send)
                line = bridge.ask(main=True, character_id=who)
                request_id = posting.result(timeout=5)
            check("desktop admission returns the same durable request to the game",
                  line == text.strip() and line.request_id == request_id and
                  game.store.input_outcomes.get(who, request_id)["state"] == "reserved")
            return line
    finally:
        bridge.close()


def ordering_and_failure():
    with closing(CampaignStore.open_or_create("c138_ordering")) as store, closing(Bridge()) as bridge:
        receipts = store.input_outcomes
        with bridge.campaign("c138_ordering", "traveler", outcomes=receipts), ThreadPoolExecutor(max_workers=2) as pool:
            seat = bridge.seat("traveler")
            phone = seat.grant()
            seat.open_prompt(main=True, menu=False)
            ticket = seat.state()
            queued = threading.Event()
            put = seat.inbox.put_nowait
            saves = []
            reserve = receipts.reserve

            def enqueue(item):
                put(item)
                queued.set()

            def fail_once(character, request, text):
                saves.append((threading.get_ident(), text))
                if len(saves) == 1:
                    raise sqlite3.OperationalError("simulated unavailable disk")
                return reserve(character, request, text)

            def phone_sends(previous, held):
                try:
                    check("a queued desktop submission loses when takeover precedes durable reservation",
                          not previous.result(timeout=4))
                    check("a failed reservation leaves the same prompt available",
                          not seat.submit(phone, held, "first phone try", request_id=held.request_id)
                          and seat.state() == held and not receipts.recent("traveler"))
                    return seat.submit(phone, held, "phone retry", request_id=held.request_id)
                except BaseException:
                    bridge.close()
                    raise

            try:
                with patch.object(seat.inbox, "put_nowait", side_effect=enqueue):
                    posted = pool.submit(seat.submit, seat.desktop, ticket, "old desktop", request_id=ticket.request_id)
                    check("the desktop has submitted but cannot acknowledge before the game reads", queued.wait(4) and not posted.done())
                held = seat.claim(phone, ticket, "takeover")
                retry = pool.submit(phone_sends, posted, held)
                with patch.object(receipts, "reserve", side_effect=fail_once):
                    line, request = seat.read()
                check("only the game owner attempts both reservation writes, and the acknowledged retry is durable",
                      retry.result(timeout=4) and (line, request) == ("phone retry", held.request_id) and
                      saves == [(threading.get_ident(), "first phone try"), (threading.get_ident(), "phone retry")] and
                      receipts.get("traveler", request)["state"] == "reserved")
                seat.finish_prompt()
                seat.open_prompt(main=True, menu=False)
                current = seat.state()
                queued.clear()
                with patch.object(seat.inbox, "put_nowait", side_effect=enqueue):
                    closing_send = pool.submit(seat.submit, phone, current, "too late", request_id=current.request_id)
                    check("a submission is waiting for the closing host", queued.wait(4))
                bridge.close()
                check("closing before a reservation unblocks its sender and creates no receipt",
                      not closing_send.result(timeout=4) and receipts.get("traveler", current.request_id) is None)
            finally:
                bridge.close()


def immediate_replacement(resume):
    name = "c138_immediate_resume" if resume else "c138_immediate_claim"
    with closing(CampaignStore.open_or_create(name)) as store, closing(Bridge()) as bridge:
        with bridge.campaign(name, "first", outcomes=store.input_outcomes), ThreadPoolExecutor(max_workers=2) as pool:
            seat = bridge.seat("first")
            seat.open_prompt(main=True, menu=False)
            old_ticket = seat.state()
            try:
                old = pool.submit(seat.submit, seat.desktop, old_ticket, "old choice", request_id=old_ticket.request_id)
                deadline = time.monotonic() + 4
                while seat.inbox.empty() and not old.done() and time.monotonic() < deadline:
                    time.sleep(0.002)
                check("the superseded sender is queued before the game starts reading", not seat.inbox.empty())
                if resume:
                    check("the active connection detaches while awaiting admission",
                          seat.detach(seat.desktop, old_ticket, time.monotonic() + 60))
                    screen, current = seat.desktop, seat.resume(seat.desktop, old_ticket)
                else:
                    screen = seat.grant()
                    current = seat.claim(screen, old_ticket, "change-screen")
                check("losing authority releases the pending sender before the reader starts", not old.result(timeout=3))
                fresh = pool.submit(seat.submit, screen, current, "new choice", request_id=current.request_id)
                deadline = time.monotonic() + 4
                while not fresh.done() and time.monotonic() < deadline:
                    with bridge.lock:
                        proposal = seat._proposal
                        if proposal is not None and proposal.text == "new choice":
                            break
                    time.sleep(0.002)
                check("the new connection can post immediately while the owner has still not read",
                      not fresh.done() and not store.input_outcomes.recent("first"))
                check("the owner receives the replacement exactly once",
                      seat.read() == ("new choice", current.request_id) and fresh.result(timeout=3) and
                      store.input_outcomes.start("first", current.request_id, "new choice"))
            finally:
                bridge.close()


def purchase(crash):
    name = "c138_shop_crash" if crash else "c138_shop_complete"
    with closing(simlib.campaign(name, seed=7, minutes=120, location="trading_square")) as game:
        scene = game.scene
        who = scene.acting
        scene.enter("trading_square")
        buyer = scene.player_of(who)
        buyer.character.coins = 500_000
        game.store.save_player(buyer)
        for npc in scene.present:
            simlib.view(npc).met = True
        seller, offer = next((s, w) for s in scene.shop_data()["sellers"] for w in s["wares"] if w["kind"] == "stock")
        before = buyer.character.coins
        uid = offer["key"]
        item_name = next(item.name for _, item, _ in scene.stock_here() if item.uid == uid)
        held_before = sum(item.quantity for item in buyer.character.inventory if item.name == item_name)
        line = admitted(game, f"  #shopbuy stock {seller['id']} {uid} {offer['price']}  ")
        if crash:
            game.crash_after_commit("command:shopbuy")
            try:
                scene.play(line)
            except Interrupt:
                pass
            else:
                raise AssertionError("the game did not stop after the real purchase committed")
            check("the committed purchase still has presentation to deliver", bool(game.store.unshown()))
        else:
            check("the purchase returns through the ordinary command close", scene.play(line))
        scene = game.reopen(opening=False)
        receipts = game.store.input_outcomes
        row, = receipts.recent(who)
        check("the new screen discovers the purchase and knows whether the input finished",
              row["request_id"] == line.request_id and row["state"] == ("interrupted" if crash else "complete"))
        deeds = [op for op in row["operations"] if op["kind"] == "command:shopbuy" and not op["world"]]
        check("the stored purchase identifies the item and amount actually paid",
              len(deeds) == 1 and deeds[0]["result_facts"]["bought"] == uid
              and any(r["kind"] == "gained" and r["quantities"] == {r["item"]: 1}
                      and any(i.uid == r["item"] and i.name == item_name for i in scene.player_of(who).character.inventory)
                      for r in deeds[0]["rows"])
              and any(r["kind"] == "paid" and r["amount"] == offer["price"] for r in deeds[0]["rows"]))
        buyer = scene.player_of(who).character
        check("the saved purse and inventory agree with the receipt",
              buyer.coins == before - offer["price"] and
              sum(item.quantity for item in buyer.inventory if item.name == item_name) == held_before + 1)
        if crash:
            scene.open_world()
            check("existing recovery presents the outstanding operation once",
                  scene.recover_unshown() and not scene.recover_unshown() and not game.store.unshown())
        digest = statehash.digest(game.store)
        check("a duplicate delivery and repeated receipt lookup neither advance dice nor apply the purchase again",
              scene.play(line) and receipts.get(who, line.request_id) == row and statehash.digest(game.store) == digest)
        if not crash:
            with patch("storage.input_outcomes.time.time", return_value=time.time() + 86_400 * (operation.RETENTION["input_outcome_days"] + 1)):
                check("after expiry even a saved request ID cannot look up its old receipt",
                      receipts.get(who, line.request_id) is None and not receipts.recent(who))
                admitted(game, "#pack", stale_request=line.request_id)


def gear_and_undone():
    with closing(simlib.campaign("c138_gear", seed=4, minutes=120, location="trading_square")) as game:
        scene = game.scene
        who = scene.acting
        scene.enter("trading_square")
        char = scene.player_of(who).character
        slot, worn = next(iter(char.equipment.items()))
        command = f"#gearunequip {slot}"
        first = admitted(game, command)
        scene.play(first)
        check("the first button actually puts the equipped item away",
              slot not in char.equipment and any(item.uid == worn.uid for item in char.inventory))
        second = admitted(game, command)
        scene.play(second)
        check("repeating the button on the empty slot leaves one item in the pack",
              sum(item.uid == worn.uid for item in char.inventory) == 1)
        line = admitted(game, "I look for a path.")

        def left_undone(intent, text):
            operation.did("found the hidden path")
            operation.not_done("no path was found")

        with patch.object(stub, "plan", [{"kind": "look"}]), patch.object(scene, "on_look", left_undone):
            scene.play(line)
        private = "a private line from the host's refusal log"
        diagnostics = admitted(game, "#refusals")
        captured = simlib.quiet_console()
        with patch.object(refusals, "SESSION", [{"kind": "silent", "text": private, "why": "fixture", "asked": "", "turn": 1}]):
            scene.play(diagnostics)
        check("the local diagnostic actually displayed the private line",
              any(private in words for _, words in captured))
        game.reopen(opening=False)
        book = game.store.input_outcomes
        one, = [op for op in book.get(who, first.request_id)["operations"] if op["kind"] == "command:gearunequip"]
        two, = [op for op in book.get(who, second.request_id)["operations"] if op["kind"] == "command:gearunequip"]
        check("the recovered result distinguishes a real gear change from an empty-slot attempt",
              worn.name in one.get("result", "") and "Nothing is equipped" in two.get("result", ""))
        looked, = [op for op in book.get(who, line.request_id)["operations"] if op["kind"] == "action:look"]
        check("an undone step does not present its speculative deed as something that happened",
              looked["stood"] is False and looked["undone"] == "no path was found" and "found the hidden path" not in looked["did"])
        authored = book.get(who, diagnostics.request_id)
        check("desktop diagnostics never become a shareable gameplay result",
              private not in str(authored) and all(not op.get("result") for op in authored["operations"]))


def quest_and_rumor():
    with closing(simlib.campaign("c138_quest_rumor", seed=7, minutes=120, location="trading_square")) as game:
        scene = game.scene
        who = scene.acting
        scene.enter("trading_square")
        player = scene.player_of(who)
        quest = {"id": "carry_salt", "title": "Carry the salt", "kind": "deliver", "letter": "F",
                 "guild": False, "count": 1, "progress": 0}
        player.quests.append(quest)
        game.store.save_player(player)
        scene.standing_report("contract_done", None, "an earlier contract")
        state = game.store.load_world_state()
        tale = next(entry for entry in state["news"] if entry.get("deed"))
        deed = tale["deed"]
        deed["twisted"] = True
        tale["text"] = "A false tale told of the old contract."
        game.store.save_world_state(state)
        index = [e["deed"]["id"] for e in scene.rumor_items()].index(deed["id"]) + 1

        def play(command):
            line = admitted(game, command)
            scene.play(line)
            return line.request_id

        abandon = "#questabandon " + quest["id"]
        dropped, stale = play(abandon), play(abandon)
        with patch.object(checks, "roll", return_value=("success", 1)):
            corrected, already_true = play(f"#correct {index}"), play(f"#correct {index}")
        scene = game.reopen(opening=False)

        def receipt(request, name):
            return next(op for op in game.store.input_outcomes.get(who, request)["operations"] if op["kind"] == "command:" + name)

        check("the reopened campaign really dropped the contract",
              all(q["id"] != quest["id"] for q in scene.player_of(who).quests))
        check("an abandoned contract and a stale repeat identify the same contract and opposite outcomes",
              receipt(dropped, "questabandon")["result_facts"] == {"quest": quest["id"], "abandoned": True} and
              receipt(stale, "questabandon")["result_facts"] == {"quest": quest["id"], "abandoned": False})
        saved = next(e for e in game.store.load_world_state()["news"] if e.get("deed", {}).get("id") == deed["id"])
        check("the reopened campaign really changed a false tale to its true text",
              saved["deed"]["twisted"] is False and saved["text"] == deed["true"])
        check("a successful correction and an already true tale recover distinct results for the same deed",
              receipt(corrected, "correct")["result_facts"] == {"deed": deed["id"], "corrected": True} and
              receipt(already_true, "correct")["result_facts"] == {"deed": deed["id"], "corrected": False})


def two_deeds(crash):
    name = "c138_two_interrupted" if crash else "c138_two_partial"
    with closing(simlib.campaign(name, seed=4, minutes=120, location="trading_square")) as game:
        scene = game.scene
        who = scene.acting
        scene.enter("trading_square")
        text = admitted(game, "I look around and then wait near the well.")
        initial = scene.player_of(who).character.coins

        def first(intent, line):
            purse.move(scene.player_of(who).character, 17, "find", say="")

        def second(intent, line):
            purse.move(scene.player_of(who).character, 61, "find", say="")
            raise LLMError("the second deed could not finish")

        with patch.object(stub, "plan", [{"kind": "look"}, {"kind": "wait"}]), \
             patch.object(scene, "on_look", first), patch.object(scene, "on_wait", second):
            if crash:
                game.crash_after_commit("action:look")
                try:
                    scene.play(text)
                except Interrupt:
                    pass
                else:
                    raise AssertionError("the game did not stop between the two actions")
            else:
                check("a line that stood in part continues the game", scene.play(text))
        scene = game.reopen(opening=False)
        row = game.store.input_outcomes.get(who, text.request_id)
        own = [op["kind"] for op in row["operations"] if not op["world"]]
        check("the outcome names just the first deed when the second was interrupted or rolled back",
              row["state"] == ("interrupted" if crash else "partial") and "action:look" in own and "action:wait" not in own
              and scene.player_of(who).character.coins == initial + 17)
        if not crash:
            check("world upkeep is distinguishable from the character's deeds",
                  any(op["world"] for op in row["operations"]))


def using_items():
    import random
    from engine import battlefield_builder, combat, inventory, spells
    from scenes import combat_scene
    from services.fight import FightSpec

    with closing(simlib.campaign("c138_item", seed=7, location="south_fields")) as game:
        scene, who = game.scene, game.scene.acting
        scene.enter("south_fields")
        char = scene.player_of(who).character
        def use(item):
            sent = admitted(game, f"#useitem {item.name}")
            scene.play(sent)
            return next(op for op in game.store.input_outcomes.get(who, sent.request_id)["operations"] if op["kind"] == "command:useitem")

        draught = inventory.make_good("healing_draught", 3)
        char.inventory = [draught]
        char.health = 1
        used = use(draught)["result_facts"]
        check("the inventory button records the actual split dose, its source, character and restored health",
              used.get("source_item") == draught.uid and used.get("item") and used["item"] != draught.uid
              and used.get("consumer") == who and used.get("consumed") is True
              and used.get("pools", {}).get("health") == {"before": 1, "after": char.health} and draught.quantity == 2)
        codex = spells.make_codex(1, random.Random(7))
        spells.plain_codex(codex)
        char.inventory.append(codex)
        learned = use(codex)["result_facts"]
        spell = next(a for a in char.actives if a.name == codex.spell["name"])
        check("reading a codex records the exact codex and learned spell", learned.get("item") == codex.uid
              and learned.get("learned") == {"id": spell.id, "rank": spell.rank} and codex not in char.inventory)
        tome = inventory.make_good(spells.book_for(2))
        char.inventory.append(tome)
        refused = use(tome)
        check("a rank book above the reader's level stays in the pack and the reason survives",
              refused["result_facts"].get("consumed") is False and refused["result_facts"].get("item") == tome.uid
              and bool(refused["result"]) and tome in char.inventory)

        service = combat_scene.service_of(scene, random.Random(11))
        wolf = scene.world.bestiary["wolf"]
        enemy = combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf", "near")
        fight, _ = service.begin(FightSpec(creature=wolf, enemies=[enemy], battlefield=battlefield_builder.duel_ground(), place="field"))
        scene.combat = combat_scene.CombatScene(scene, fight, wolf.name)
        fight.player.hp = 1
        used = use(draught)["result_facts"]
        check("in combat the receipt identifies the split dose, its source, fighter and healing",
              used.get("source_item") == draught.uid and used.get("item") and used["item"] != draught.uid
              and used.get("consumer") == fight.player.id and used.get("consumed") is True
              and used.get("pools", {}).get("health") == {"before": 1, "after": fight.player.hp} and draught.quantity == 1)
        refused = use(draught)
        check("the second use in a combat round preserves the refusal and spends no item",
              "already used" in refused["result"] and draught.quantity == 1)
        east = inventory.make_good("healing_draught").model_copy(update={"uid": "east", "source": "East Mill"})
        west = inventory.make_good("healing_draught").model_copy(update={"uid": "west", "source": "West Mill"})
        char.inventory = [east, west]
        picked, reason = service.item_for(fight, "healing draught", fight.player)
        check("a named ally does not break a tie between differently sourced draughts",
              picked is None and reason == "Which one: healing draught (East Mill) or healing draught (West Mill)?")
        check("the named combat draught keeps its source",
              service.item_for(fight, "healing draught from West Mill", fight.player)[0] is west)


def retention_and_migration():
    source = Path(__file__).resolve().parents[2] / "data/replay/sessions/stub_fight/start.db"
    name = "c138_old_save"
    folder = simlib.saves_path(name)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / DB_NAME
    shutil.copyfile(source, path)
    with closing(sqlite3.connect(path)) as db:
        snapshot = SimpleNamespace(_db=db, _lock=threading.RLock())
        baseline = statehash.digest(snapshot)
        # (c138) V21 added only the receipt table and its indexes to the existing campaign.
        check("the scratch copy starts with an empty receipt table", db.execute("SELECT count(*) FROM input_outcomes").fetchone() == (0,))
        with db:
            db.execute("DROP TABLE input_outcomes")
            db.execute("PRAGMA user_version = 20")
        old_version = db.execute("PRAGMA user_version").fetchone()[0]
        check("the v20 fixture has its original game state and no receipt table or indexes",
              old_version == 20 and not db.execute("SELECT 1 FROM sqlite_master WHERE tbl_name = 'input_outcomes'").fetchone()
              and statehash.digest(snapshot) == baseline)
    with closing(CampaignStore.open_or_create(name)) as store:
        book = store.input_outcomes
        check("an existing save gains request storage without changing the game it contains",
              store.version > old_version and statehash.digest(store) == baseline and not book.recent("first"))
        with patch.dict(operation.RETENTION, input_outcomes=2):
            book.reserve("other", "independent", "Look")
            for i in range(5):
                token = f"request-{i}"
                book.reserve("first", token, "Walk")
                book.start("first", token, "Walk")
                book.finish("first", token, "complete")
            check("retention keeps each character's newest completed outcomes in order",
                  [r["request_id"] for r in book.recent("first")] == ["request-4", "request-3"] and
                  book.get("first", "request-0") is None)
            check("a different character's unresolved request survives the retention window",
                  book.get("other", "independent")["state"] == "reserved")
        check("all of the receipt writes preserve the old save's state digest", statehash.digest(store) == baseline)


using_items()
lost_before_play()
quest_and_rumor()
immediate_replacement(resume=False)
immediate_replacement(resume=True)
gear_and_undone()
competing_host()
dead_host()
ordering_and_failure()
purchase(crash=False)
purchase(crash=True)
two_deeds(crash=False)
two_deeds(crash=True)
retention_and_migration()
print("ALL PASS", file=sys.__stdout__)
