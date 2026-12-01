"""An own-pack question gets this actor's actual possessions, including a hand-held object, on the page."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from core.interrupts import Interrupt
from engine import inventory, objects, turnlog
from ui import console
from ui.gui.bridge import Bridge
from ui.gui.handoff import AcceptedInput


class Page(console.Channel):
    def __init__(self):
        self.views, self.texts = [], []

    def write(self, text, end="\n"):
        self.texts.append(text)

    def panel(self, name, data):
        if name == "inventory":
            self.views.append(data)
        return True


class Reader(simlib.Stub):
    def a_AuditMeaning(self, prompt, schema):
        return {"meaning": "The shopper looks in their pack."}

    def a_AuditVerdict(self, prompt, schema):
        return {"matches": True}

    def a_Narration(self, prompt, schema):
        return dict(super().a_Narration(prompt, schema), text="Inside your pack you find a full royal flask.")


def submit(ws, key, words):
    request = AcceptedInput(words, key, words)
    assert ws.store.input_outcomes.reserve(ws.acting, key, words) == "accepted"
    ws.play(request)
    return request, ws.store.input_outcomes.get(ws.acting, key)


def test():
    source = "I inspect my bag before leaving. Do I have a bandage and a full royal flask?"
    reader = Reader("warrior", 88)
    with simlib.install(reader), closing(simlib.campaign("pack_observation", seed=88, location="trading_square", minutes=120)) as game:
        simlib.quiet_console()
        original = game.scene
        original.opening()
        roles = ("arden", "bex", "corin", "dev")
        scenes, pages, carried = [], [], []
        for i, actor_id in enumerate(roles):
            state = original.player_of(original.acting).model_copy(deep=True)
            state.character.id, state.character.name = actor_id, actor_id.title()
            state.character.inventory = [inventory.make_good("bandage", i + 1)]
            game.store.save_player(state, actor_id)
            tool = objects.make(game.store, state.location, actor_id + "'s counting slate", what="A dry stone tablet.", minute=original.minutes)
            assert not objects.take(game.store, tool, actor_id, original.minutes)
            carried.append(tool.name)
            page = Page()
            with console.use(page):
                ws = game.session.scene(game.catalog, state)
                ws.opening()
            page.texts.clear()
            page.views.clear()
            pages.append(page)
            scenes.append(ws)
        for i, ws in enumerate(scenes):
            # Each primary independently suggests an unrelated step for an explicit inspection; the false writer is available.
            reader.plan = [dict(kind="move", destination="watch_tower")]
            count_narration = reader.calls.get("Narration", 0)
            with patch.object(turnlog, "shown", wraps=turnlog.shown) as public:
                request, receipt = submit(ws, "inspect", source)
            logged = [call.args for call in public.call_args_list]
            assert any(kind == "inventory" and "bandage" in words for kind, words in logged), logged
            assert not any(ws.SILENT in words for _, words in logged), logged
            assert pages[i].views, (ws.acting, receipt)
            view = pages[i].views[-1]
            assert [(x["name"], x["qty"]) for x in view["items"]] == [("bandage", i + 1)], view
            assert {x["name"] for x in view["carried"]} == {carried[i]}, (roles[i], view["carried"])
            assert view["equipped"] and not {x["name"] for x in view["equipped"]} & {"bandage"}
            assert "royal flask" not in str(view) and not any("full royal flask" in line for line in pages[i].texts)
            assert count_narration == reader.calls.get("Narration", 0)
            assert game.store.load_player(roles[i]).location == "trading_square"
            evidence = [op["result_facts"].get("inventory") for op in receipt["operations"] if op["kind"] == "action:look"]
            assert len(evidence) == 1 and evidence[0]["carried"] == view["carried"]
            assert game.store.input_outcomes.reserve(ws.acting, "inspect", source) == "duplicate"
            before = len(pages[i].views)
            ws.play(request)
            assert len(pages[i].views) == before
            assert all(not any(roles[i] + "'s counting slate" in str(v) for v in p.views) for j, p in enumerate(pages) if j != i)

        owner = scenes[0]
        inspected = "I check my pack before setting out. Do I have my trail ration and a full waterskin?"
        current = objects.make(game.store, "trading_square", "a tin flask", what="Dented tin.", minute=owner.minutes)
        assert not objects.take(game.store, current, owner.acting, owner.minutes)
        old = objects.carried(game.store, owner.acting)[0]
        original_prepare = owner.prepare_step
        def handover(i, plan, line):
            result = original_prepare(i, plan, line)
            assert getattr(plan[i], "_pack_viewer", None) == owner.acting
            with owner.store.exempt(), owner.store.transaction():
                objects.drop(owner.store, old, "trading_square", owner.minutes)
                assert not objects.take(owner.store, owner.store.load_entity(old.ref), roles[1], owner.minutes)
            return result
        with patch.object(owner, "prepare_step", side_effect=handover):
            _, refreshed = submit(owner, "after-transfer", inspected)
        hand = pages[0].views[-1]["carried"]
        assert hand == [dict(name=current.name, detail="Dented tin.")], (hand, refreshed)
        assert old.ref in [e.ref for e in objects.carried(game.store, roles[1])]
        baseline = len(pages[0].views)
        reader.plan = [dict(kind="look")]
        with patch.object(config, "PACK_OBSERVATION", False):
            submit(owner, "old-ordinary-read", inspected)
        assert len(pages[0].views) == baseline and any("full royal flask" in line for line in pages[0].texts)
        reader.plan = [dict(kind="look")]
        before = len(pages[0].views)
        submit(owner, "foreign", "I look inside Bex's pack.")
        assert len(pages[0].views) == before
        submit(owner, "nonmaterial", "I inspect my bag. Do I have a contract with the guard?")
        assert len(pages[0].views) == before, "A separate contract question disappeared inside the inventory view."
        submit(owner, "abstract", "I check my inventory. Do I have a reservation?")
        assert len(pages[0].views) == before, "A determiner cannot make a reservation an inventory item."
        reader.plan = [dict(kind="look"), dict(kind="move", destination="watch_tower")]
        _, joined = submit(owner, "mixed", "I check my pack. I walk to the watch tower.")
        assert game.store.load_player(roles[0]).location == "watch_tower" and len(pages[0].views) == before + 1, joined
        game.reopen(opening=False)
        assert game.store.load_player(roles[0]).location == "watch_tower"
        recovered = game.store.input_outcomes.get(roles[0], "inspect")
        assert any(op["result_facts"].get("inventory") for op in recovered["operations"])
        print("PASS four actor inventories, actual named entities and equipment, no unconstrained narrator, duplicate and reopen, independent move")


def recovered_window():
    with simlib.install(Reader("warrior", 88)), closing(simlib.campaign("pack_presentation", seed=88, location="trading_square")) as game:
        ws = game.scene
        ws.opening()
        who = ws.acting
        state = ws.player_of(who)
        state.character.inventory = [inventory.make_good("flour", 2)]
        game.store.save_player(state, who)
        game.crash_after_commit("action:look")
        question = "What’s in my pack? Do I have any flour?"
        try:
            submit(ws, "view", question)
        except Interrupt:
            pass
        else:
            raise AssertionError("inventory was not interrupted at commit")
        ws = game.reopen(opening=False)
        waiting = [e for e in game.store.unshown().values() if e.get("kind") == "action:look" and e["actor"] == who]
        assert len(waiting) == 1 and waiting[0]["calls"][0][0] == "inventory_observation", waiting
        state = ws.player_of(who)
        state.character.inventory.clear()
        game.store.save_player(state, who)
        with closing(Bridge()) as bridge, bridge.campaign(game.name, who, outcomes=game.store.input_outcomes):
            bridge.install()
            try:
                assert ws.recover_unshown()
                panels = [ev for _, ev in bridge.since(0, timeout=0) if ev["k"] == "panel" and ev["name"] == "inventory"]
                assert len(panels) == 1 and [(x["name"], x["qty"]) for x in panels[0]["data"]["items"]] == [("flour", 2)], panels
                assert panels[0]["data"]["equipped"] and not ws.recover_unshown()
                assert game.store.input_outcomes.reserve(who, "view", question) == "duplicate"
                ws.play(AcceptedInput(question, "view", question))
                assert sum(ev["k"] == "panel" and ev["name"] == "inventory" for _, ev in bridge.since(0, timeout=0)) == 1
                assert not game.store.load_player(who).character.inventory
            finally:
                bridge.uninstall()
    print("PASS committed actor-private snapshot recovered once to the real inventory pane after a later transfer")


def terminal_and_lost_screen():
    class Terminal(console.Channel):
        def __init__(self):
            self.text = []
            self.disconnect = False

        def write(self, text, end="\n"):
            self.text.append(text)

        def panel(self, name, data):
            if name == "inventory" and self.disconnect:
                raise Interrupt("the screen closed before the inventory appeared")
            return False

    device = Terminal()
    rows = []
    with (simlib.install(Reader("warrior", 18)), console.use(device), patch.object(config, "TURN_LOG", True),
          patch.object(turnlog, "_write", side_effect=rows.append),
          closing(simlib.campaign("pack_reopened_terminal", seed=18, location="trading_square")) as game):
        ws = game.scene
        state = ws.player_of(ws.acting)
        state.character.inventory = [inventory.make_good("bandage", 2)]
        game.store.save_player(state, ws.acting)
        ws = game.reopen(opening=True)
        device.text.clear()
        submit(ws, "reopened", "I inspect my pack.")
        shown = [piece for row in rows for piece in row.get("shown", [])]
        assert any("bandage" in line for line in device.text) and not any(ws.SILENT in line for line in device.text), device.text
        assert any(line["kind"] == "inventory" and "bandage" in line["text"] for line in shown), shown
        assert all(ws.SILENT not in line["text"] for line in shown), shown
        device.disconnect = True
        with patch.object(turnlog, "shown", wraps=turnlog.shown) as public:
            try:
                submit(ws, "lost", "I check my bag.")
            except Interrupt:
                pass
            else:
                raise AssertionError("expected a lost display")
        assert not any(call.args[0] == "inventory" for call in public.call_args_list), "Undelivered inventory logged as shown."
        assert any(e["kind"] == "action:look" for e in game.store.unshown().values())
    print("PASS reopened terminal both displays and records the inventory, a broken display leaves it unshown")


with patch.object(config, "PACK_OBSERVATION", True, create=True):
    terminal_and_lost_screen()
    test()
    recovered_window()
