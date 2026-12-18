"""Direct writes, pre-seeded exceptional states and the guest API. No second human is assumed."""
from contextlib import redirect_stdout
from io import StringIO

from scratch import finish, game, guest, merchant, play
from engine import (actor, combat, deeds, drift, inventory, items, memory, notes, obligations, operation,
                    pulse, quarry_evidence, quests, standing)
from scenes.combat_scene import CombatScene
from storage import action_programs, contract_pages
from storage.campaign import StalePlayer


def matching_name():
    with game("staleguest") as (g, s, _, _):
        old = guest(g)
        current = g.store.load_player("guest")
        current.character.inventory.append(inventory.make_good("torch"))
        g.store.save_player(current, "guest")
        assert not g.store.versioned_actor_rows
        other = g.session.scene(g.catalog, old)
        play(other, "#quests")
        assert not g.store.load_player("guest").character.inventory
        assert g.store.load_player().character.id == s.acting
        print("Scene", "saved guest lost a torch on a stale guest view, host unchanged")
        row = g.store.load_player("guest")
        assert row.character.id == "guest"
        try:
            g.store.require_current_player(row, "player")
        except StalePlayer:
            pass
        else:
            raise AssertionError("cross-slot version accepted")
        g.store.refresh_player(row)
        assert row.character.id == s.acting
        print("Refresh", "guest object took host identity in default binding")


def renamed():
    with game("renamed") as (g, s, _, _):
        p = s.player_of(s.acting)
        p.character.id = "traveller"
        hood = items.make("warded_hood")
        p.character.inventory.append(hood)
        g.store.save_player(p)
        with g.store.character_rows("traveller") as ok:
            assert ok and g.store.active_player_slot == "player"
        play(s, "#gearequip " + hood.uid)
        g.reopen(False)
        slots = [(slot, g.store.load_player(slot).character.id) for slot in g.store._players.ids()]
        assert slots == [("player", "traveller"), ("traveller", "traveller")]
        print("Renamed", slots)


def side_rows():
    with game("side") as (g, s, _, _):
        b = g.store
        guest(g)
        b.save_story(["host"], {"text": "host"})
        b.save_talk({"speaker": "host"})
        b.save_question({"kind": "host"}, s.acting)
        with b.character_rows("guest") as bound:
            assert bound and not b.load_talk() and not b.load_story()[0]
            b.save_story(["guest"], {"text": "guest"})
            b.save_talk({"speaker": "guest"})
            b.save_question({"kind": "guest"}, "guest")
        assert b.load_story()[0] == ["host"] and b.load_talk()["speaker"] == "host"
        with b.character_rows("absent") as bound:
            assert not bound
            b.save_story(["misdirected"], {})
            b.clear_talk()
        with b.character_rows("guest"):
            b.clear_question()
        assert not b.load_question("player") and b.load_question("guest")["kind"] == "guest"
        b.save_question({"kind": "clarify", "data": {"compound": {"actor": "guest"}}}, "player")
        assert b.load_question("player") is None
        print("Side rows", b.load_story()[0], "host talk cleared, question lost")
        for stem, primary, second in (("visitors", [["a", 1]], [["b", 2]]),
                                      ("telling", {"a": 1}, {"b": 2}),
                                      ("deferred", [{"kind": "persona"}], [{"kind": "arc"}])):
            put = getattr(b, "save_" + stem)
            put(primary)
            with b.character_rows("guest"):
                put(second)
            assert getattr(b, "load_" + stem)() == second
        with b.character_rows("guest"):
            b.clear_telling()
        assert not b.load_telling()
        print("Shared", "last writer for visitors, telling, deferred")
        b.leave_notice("fight_let_go", "one")
        with b.character_rows("guest"):
            assert b.take_notice("fight_let_go") == "one"
        assert b.take_notice("fight_let_go") is None


def fights():
    with game("fight") as (g, s, _, _):
        b = g.store
        other = guest(g)
        wolf = s.world.bestiary["wolf"]
        foe = combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf", "near")
        with redirect_stdout(StringIO()), s.operation("audit") as op:
            s.combat = CombatScene.begin(s, wolf, [foe], "It is on you:")
        assert op.state == "committed", s.last_failure
        raw = b.load_combat()
        second = g.session.scene(g.catalog, other)
        with actor.bind(second.actor), b.character_rows("guest") as ok:
            assert ok and raw and raw == b.load_combat()
            resumed = CombatScene.resume(second, raw)
            assert resumed and resumed.fight.player.name == s.combat.fight.player.name
            b.let_fight_go()
        assert not b.load_combat()
        print("Fight", "guest could resume and clear host encounter")


def memory_rows():
    with game("memories") as (g, s, _, _):
        b = g.store
        n = merchant(s)
        original = memory.keep(n, "A sale.", day=1, turn=1, subject="player", about="shop")
        b.save_npc(n)
        fake = dict(id="other", memories=[dict(id=original.id, dirty=True, text="Wrong hire.", day=2,
                                              turn=1, weight=2, count=1)])
        b._save_hire_memories(fake, "guest")
        assert b.npc_memories(n.id)[0].text == "Wrong hire."
        b.forget_memory(original.id)
        assert not b.npc_memories(n.id)
        print("Memory", "hire edited NPC memory by row number, then forgotten")


def ledgers():
    with game("ledgers") as (g, s, _, _):
        b = g.store
        guest(g)
        who = "absent"
        assert b.player_text(who) is None
        runs = b.input_outcomes
        assert runs.reserve(who, "r", "look") == "accepted"
        assert not runs.start(who, "r", "pay") and runs.start(who, "r", "look")
        op = operation.Operation("audit", "action:look", 1, 0, b.revision(), actor="guest")
        op.rows = [{"kind": "seen", "of": "guest"}]
        with b.transaction(), b.in_operation():
            runs.progress(who, "r", op, world=False)
            if not b.contract_pilot:
                action_programs.install(b)
                contract_pages.install(b)
            contract_pages.save(b, op, {who: ["guest's action"]})
            op.actor = who
            action_programs.record(b, op, "test", 0, {"accepted": True})
            b.commit_operation(op)
        assert runs.finish(who, "r", "complete")
        assert runs.get(who, "r")["operations"][0]["rows"] == [{"kind": "seen", "of": "guest"}]
        assert b.find_operation("audit")["actor"] == who and b.unshown()["audit"]["actor"] == who
        assert contract_pages.pending(b, who) and action_programs.steps(b, who, "test")
        b.mark_shown(op.id)
        assert op.id not in b.unshown()
        contract_pages.acknowledge(b, who, op.id)
        assert not contract_pages.pending(b, who)
        b.journal(600, "audit", actor=who)
        assert b.journal_tail(actor=who)
        notes.mark(b, {who: [next(iter(notes.NOTES))]})
        quarry_evidence.keep_owner(b, who, "beast:unknown")
        assert b.load_quarry_evidence()["pins"][who] and b.load_notes_shown()[who]
        print("History", "no player row for", who, "but input, op, page, step, journal, hint and quarry accepted")


def snapshots():
    with game("snapshots") as (g, s, _, _):
        b = g.store
        # A caller that keeps an old collection across a second writer loses that writer's addition.
        b.save_world_state(pulse.empty_state(s.minutes))
        old = b.load_world_state()
        deeds.log(b, "settled", s.minutes, "parth", by="absent")
        assert b.load_world_state()["deeds"][-1]["by"] == "absent"
        b.save_world_state(old)
        assert not b.load_world_state().get("deeds")
        for stem, example in (("arcs", {**b.load_arcs(), "arcs": [{"id": "one"}]}), ("dungeons", [{"id": "one"}]),
                              ("act_pending", {"player": {}}), ("act_rulings", {"player": [1]}),
                              ("fall_warned", {"player": {"place": "parth"}}),
                              ("discoveries", {**b.load_discoveries(), "places": [{"id": "one"}]}), ("invitations", [{"actor": "player"}]),
                              ("notes_shown", {"player": ["new"]}), ("quarry_evidence", {"pins": {"player": "x"}})):
            put, read = getattr(b, "save_" + stem), getattr(b, "load_" + stem)
            before = read() or ([] if isinstance(example, list) else {})
            put(example)
            assert read() == example, stem
            put(before)
            assert read() != example, stem
        old = b.load_place("parth")
        now = b.load_place("parth")
        inventory.leave_on_ground(now, inventory.make_good("torch"), s.minutes)
        b.save_place(now)
        b.save_place(old)
        assert not b.load_place("parth").ground
        print("Snapshots", "intervening deed, collections and ground credit erased")


def stale_board():
    with game("board", location="parth") as (g, s, _, _):
        b = g.store
        n = merchant(s)
        def ask(title, creature):
            q = quests._quest("hunt", "F", title, s.minutes, False, creature=creature)
            q.update(issuer=n.id, issuer_name=n.name)
            return obligations.open_(b, "request", n.id, s.acting, title, s.minutes, terms=q)
        old = ask("Hunt a wolf", "wolf")
        clicked = s.board_data()["requests"][0]
        obligations.close(b, old, "released", "no_answer", s.minutes, remember=False)
        ask("Hunt a boar", "boar")
        play(s, "#boardrequest " + clicked["npc"])
        taken, = g.reopen(False).player.quests
        assert taken["title"] != clicked["title"]
        print("Stale request", clicked["title"], "accepted", taken["title"])


def drift_owner():
    with game("decay") as (g, s, _, _):
        b = g.store
        other = guest(g)
        p = s.player_of(s.acting)
        standing.add(p, "parth", "guards", 30, 0)
        b.save_player(p)
        delta = {}
        drift.standing(b, {}, 100 * 1440, delta)
        assert delta["standing"]
        drift.apply_player(other, delta)
        b.save_player(other, "guest")
        g.reopen(False)
        assert g.store.load_player("guest").standing["parth"]["guards"][0] < 0
        print("Standing", "host decay applied to guest", delta["standing"])


def endings():
    from engine import events
    with game("endings", location="parth") as (g, s, _, _):
        b = g.store
        other = guest(g)
        state = pulse.empty_state(s.minutes)
        th = dict(id="aid", place="parth", title="A blockade", groups=["everyone"],
                  tier="campaign", status="active", changes=[dict(by="guest")], stages=[dict(description="A blockade.")], stage=0)
        state["threads"].append(th)
        b.save_world_state(state)
        with redirect_stdout(StringIO()), s.operation("audit") as op:
            events.finish(s, state, th, "lifted the blockade", "victory", contributors=["guest"])
            b.save_world_state(state)
        assert op.state == "committed", s.last_failure
        p = g.reopen(False).player
        assert g.store.load_world_state()["deeds"][-1]["by"] == "guest"
        assert p.character.coins > 1000 and g.store.load_player("guest").character.coins == other.character.coins
        print("Event", "guest deed, host reward", p.character.coins - 1000)
    with game("fallen") as (g, s, _, _):
        other = guest(g)
        other.homes["parth"] = dict(day=1, upgrades=[])
        g.store.save_player(other, "guest")
        state = pulse.empty_state(s.minutes)
        state["player_events"].append(dict(kind="fell", town="parth", title="A fall"))
        g.store.save_world_state(state)
        events.apply_player_events(s)
        assert not g.store.load_world_state()["player_events"]
        assert g.store.load_player("guest").homes["parth"] == other.homes["parth"]
        print("Town", "host with no house consumed fall before guest processing")


def arc_pay():
    with game("arc", location="parth") as (g, s, _, _):
        b = g.store
        other = guest(g)
        q = quests._quest("missing", "F", "Find the smith", s.minutes, hall="guild_house")
        with redirect_stdout(StringIO()), s.operation("audit") as op:
            s.start_arc(q)
            other.quests.append(q)
            b.save_player(other, "guest")
        assert op.state == "committed", s.last_failure
        data, mine = s.my_arc()
        assert not mine
        arc, = data["arcs"]
        with redirect_stdout(StringIO()), s.operation("audit") as op:
            s.finish_arc(data, arc, None)
        assert op.state == "committed", s.last_failure
        p = g.reopen(False).player
        assert p.character.coins > 1000 and not p.quests
        assert g.store.load_player("guest").quests[0]["progress"] == 0
        assert g.store.load_arcs()["arcs"][0]["state"] == "done"
        print("Arc", "guest job, host reward", p.character.coins - 1000)


if __name__ == "__main__":
    try:
        matching_name()
        renamed()
        side_rows()
        fights()
        memory_rows()
        ledgers()
        snapshots()
        stale_board()
        drift_owner()
        endings()
        arc_pay()
    finally:
        finish()
