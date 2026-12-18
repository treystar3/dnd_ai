"""Positive reproductions for acda4371. Assertions describe the observed faults."""
import sys
from types import SimpleNamespace

from scratch import NPC, finish, game, merchant, play
from core.models import Passive
from engine import clock, dungeons, items, obligations, public_identity, pulse, quests, regard, roads


def hires():
    with game("hires", location="lethoria_guild") as (g, s, _, seen):
        p = s.player_of(s.acting)
        p.guild_rank = "F"
        p.visited.extend(["lethoria_guild", "lethoria", "riverhaven", "riverhaven_guild"])
        p.character.coins = 4000
        g.store.save_player(p)
        names = []
        for dest in ("", "riverhaven"):
            if dest:
                play(s, "#goto riverhaven")
                play(s, "#goto riverhaven_guild")
                assert s.place.id == "riverhaven_guild"
            offer = next(x for x in s.board_hires() if x["id"] == "0-0" and x["ok"])
            names.append(offer["name"])
            play(s, "#boardhire " + offer["id"])
            assert any(offer["name"] in msg and "signs on" in msg for _, msg in seen)
        assert names[0] != names[1]
        p = g.reopen(False).player
        assert [m["name"] for m in p.party] == names and p.character.coins == 3000
        assert p.party[0]["id"] == p.party[1]["id"] == "0-0"
        memories = [[x["id"] for x in m["memories"]] for m in p.party]
        assert memories[0] == memories[1] and len(memories[0]) >= 2
        print("Hires", names, p.party_used, "same memories", memories)


def disguise():
    with game("faces", location="trading_square", minutes=100) as (g, s, _, seen):
        p = s.player_of(s.acting)
        seller = merchant(s)
        regard.meet(seller, s.acting, s.minutes)
        g.store.save_npc(seller)
        p.visited.extend([p.location, "parth"])
        c = p.character
        c.passives.append(Passive(id="gift", name="The Scarlet Rider", description="A starting perk.",
                                  tier="light", mechanic="set-rogue-swashbuckler.02"))
        c.equipment["head"] = items.make("warded_hood", "common", 1)
        g.store.save_player(p)
        faces = []
        for away in (False, True):
            if away:
                play(s, "#goto parth")
                assert s.place.id == "parth" and seller.id not in {n.id for n in s.present}
                play(s, "#disguise head as Grey Heron")
                play(s, "#goto trading_square")
            assert not public_identity.linked(g.store.load_npc(seller.id), s.acting)
            faces.append(public_identity.face_of(s, s.acting))
            shelf = next(r for r in s.shop_data()["sellers"] if r["id"] == seller.id)
            ware = next(w for w in shelf["wares"] if w["key"] == "healing_draught")
            play(s, f"#shopbuy ware {seller.id} {ware['key']} {ware['price']}")
        assert faces == ["player", "persona:player"]
        p = g.reopen(False).player
        rows = [(m.subject, m.times) for m in g.store.npc_memories(seller.id) if m.about.startswith("deed:trade:")]
        assert p.character.coins == 700 and rows == [("player", 2)]
        print("Receipts", [x for x in seen if "draught" in x[1].lower()][-3:])
        print("Trade", faces, "saved", rows, "coins", p.character.coins)


def substituted_request():
    with game("request", location="parth") as (g, s, stub, seen):
        p = s.player_of(s.acting)
        p.guild_rank = "F"
        n = merchant(s, "Ruth")
        private = quests._quest("hunt", "F", "Hunt a wolf", s.minutes, False, creature="wolf")
        private.update(issuer=n.id, issuer_name=n.name)
        obligations.open_(g.store, "request", n.id, s.acting, private["title"], s.minutes, terms=private)
        hall = g.store.load_place(s.hall_here())
        public = quests._quest("hunt", "F", "Hunt three boars", s.minutes, creature="boar", count=3)
        hall.board = [public]
        hall.board_day = clock.day(s.minutes)
        g.store.save_place(hall)
        g.store.save_player(p)
        assert not s.clerk_here() and not s.board_data()["postings"][0]["ok"]
        stub.plan = [{"kind": "accept_quest", "item": public["title"]}]
        play(s, "I accept the contract to hunt three boars.")
        action, = s.line_plan
        assert (action.kind, action.item, action.target) == ("accept_quest", public["title"], "")
        q, = g.reopen(False).player.quests
        assert q["id"] == private["id"] and g.store.load_place(hall.id).board == [public]
        assert obligations.find(g.store, q["id"]).owner == p.character.id
        print("Request", action.item, "became", q["title"], seen[0])


def roadside():
    with game("road") as (g, s, stub, seen):
        p = s.player_of(s.acting)
        p.road = roads.make_stop(s.world, "parth", "greywood", .2, 30, "A cart waits.", "merchant", "A stop")
        s.ensure_road_place(p)
        p.location = p.road["id"]
        p.visited.extend(["parth", p.location])
        n = merchant(s, "Ruth")
        q = quests._quest("hunt", "F", "Hunt a wolf", s.minutes, False, creature="wolf")
        q.update(issuer=n.id, issuer_name=n.name)
        obligations.open_(g.store, "request", n.id, s.acting, q["title"], s.minutes, terms=q)
        g.store.save_player(p)
        stub.plan = [{"kind": "accept_quest", "target": n.id, "item": q["title"]}]
        play(s, "I accept Ruth's request to hunt a wolf.")
        contract = obligations.find(g.store, q["id"])
        assert contract and any("Request taken" in msg for _, msg in seen)
        # Observe the two objects as the remover returns, without replacing any game function.
        snapshots, saved_by = [], []

        def capture(frame, event, value):
            if event == "return" and frame.f_code is pulse.remove_npc.__code__ and frame.f_locals["npc"].id == n.id:
                saved = g.store.load_player()
                snapshots.append((len(saved.quests), len(s.player_of(s.acting).quests)))
            if snapshots and event == "return" and frame.f_code is g.store.save_player.__func__.__code__:
                caller = frame.f_back
                saved_by.append((caller.f_code.co_name, caller.f_lineno, len(g.store.load_player().quests)))
        before = sys.getprofile()
        try:
            sys.setprofile(capture)
            play(s, "#goto parth")
        finally:
            sys.setprofile(before)
        play(s, "#quests")
        p = g.reopen(False).player
        assert p.location == "parth" and g.store.load_npc(n.id).gone
        assert g.store.load_entity(contract.ref).state == "released"
        assert snapshots == [(0, 1)] and [x["id"] for x in p.quests] == [q["id"]]
        print("Road", "saved/live during removal", snapshots, "reopened", p.quests[0]["title"], "released")
        print("After removal", saved_by[:4])
        print("Journal", [msg for _, msg in seen if q["title"] in msg][-2:])


def dungeon():
    with game("remade") as (g, s, _, seen):
        p = s.player_of(s.acting)
        s.ensure_dungeons()
        old = next(d for d in g.store.load_dungeons() if d["place"] == "willowmead_wetlands")
        def job(kind, title, **fields):
            return quests._quest(kind, old["boss_letter"] if kind == "dungeon_boss" else old["floors"][fields["floor"]]["letter"],
                                 title, s.minutes, dungeon=old["id"], **fields)
        p.quests.extend([job("delve", "Clear floor 1 of " + old["name"], floor=0),
                         job("dungeon_boss", "Slay " + old["boss_name"])])
        for q in p.quests:
            obligations.open_(g.store, "contract", "guild", s.acting, q["title"], s.minutes,
                              terms={"quest": q["id"]}, key=q["id"])
        g.store.meta.minutes += dungeons.D["respawn_days"] * 1440
        board = g.store.load_place("guild_house")
        board.board = [job("delve", f"Clear floor {len(old['floors'])} of {old['name']}", floor=len(old["floors"])-1)]
        board.board_day = clock.day(s.minutes)
        g.store.save_place(board)
        g.store.save_player(p)
        play(s, "look around")
        fresh = next(d for d in g.store.load_dungeons() if d["id"] == old["id"])
        assert old["name"] != fresh["name"] and old["made"] != fresh["made"]
        print("Dungeon", [(d["name"], d["made"], len(d["floors"])) for d in (old, fresh)])
        # Supply two victory callbacks. No claim that the stub fought a dungeon.
        with s.operation("audit") as op:
            def victory(f, made):
                info = dict(dungeon=fresh["id"], made=made, floor=f, chamber=len(fresh["floors"][f]["chambers"])-1)
                slain = SimpleNamespace(side="enemy", rank="boss", name=fresh["boss_name"], alive=False)
                s.dungeon_fight_over("victory", info, [slain])
            victory(0, old["made"])
            assert not any(q["progress"] for q in s.player_of(s.acting).quests)
            victory(0, fresh["made"])
            victory(len(fresh["floors"])-1, fresh["made"])
        assert op.state == "committed"
        p = g.reopen(False).player
        assert [q["progress"] for q in p.quests] == [1, 1]
        assert g.store.load_place(board.id).board == board.board
        print("Credit", [msg for _, msg in seen if msg.endswith(": done")], "other board", board.board[0]["title"])
        # Place the same character at the board with a clerk for the stale-posting check.
        p.location, p.guild_rank = board.id, "S"
        g.store.save_player(p)
        s = g.reopen(False)
        clerk = merchant(s, "Henry")
        clerk.role = "guild_clerk"
        g.store.save_npc(clerk)
        stale, = s.board_data()["postings"]
        assert stale["id"] == board.board[0]["id"] and stale["ok"]
        play(s, "#boardaccept " + stale["id"])
        refusal = [msg for _, msg in seen if "strikes it" in msg]
        assert refusal and g.store.load_place(board.id).board == board.board, seen[-5:]
        print("Board", refusal[-1], "still saved")


def wrong_person():
    for kind, words in (("attack", "I attack the merchant Lina."), ("hand_over", "I hand Lina over to the watch."),
                        ("release", "I release Lina.")):
        with game(kind, location="parth") as (g, s, stub, seen):
            b = g.store
            n = merchant(s)
            regard.meet(n, s.acting, s.minutes)
            regard.own(n, s.acting).name_known = True
            b.save_npc(n)
            guard = NPC(id="guard1", name="Marr", people="human", role="watch_captain", location="parth")
            b.save_npc(guard)
            st = b.load_place("parth")
            st.residents.append(guard.id)
            b.save_place(st)
            s.residents = [n, guard]
            with s.operation("audit") as op:
                captive = s.make_prisoner("Harlan", "Wears brown.", named=True)
            assert op.state == "committed", s.last_failure
            assert {n.id, guard.id, captive.id} <= {person.id for person in s.present}
            seen.clear()
            stub.plan = [dict(kind=kind, target=n.id)]
            play(s, words)
            assert [(a.kind, a.target) for a in s.line_plan] == [(kind, n.id)]
            p = g.reopen(False).player
            state = g.store.load_entity("captive:" + captive.id).state
            assert state == {"attack": "executed", "hand_over": "handed_over", "release": "released"}[kind]
            assert captive.id not in p.prisoners and g.store.load_npc(captive.id).gone
            assert not g.store.load_npc(n.id).gone and p.character.coins == (1012 if kind == "hand_over" else 1000)
            print(kind, "target", n.id, state, captive.id, next(msg for _, msg in seen if "Harlan" in msg))


def captive_credit():
    from random import Random
    from services.fight import Captive
    with game("huntcredit", location="greyhollow_foothills") as (g, s, stub, seen):
        p = s.player_of(s.acting)
        b = g.store
        def hunt(site):
            rng = Random(10)
            for _ in range(100):
                q = quests._hunt(s.world, b, [s.world.places[site]], s.minutes, rng)
                if q and q["creature"] == "bandit":
                    return q
            raise AssertionError(site)
        distant, local = hunt("red_badlands"), hunt(p.location)
        p.guild_rank = "S"
        p.quests.extend([distant, local])
        for q in p.quests:
            obligations.open_(b, "contract", "guild", s.acting, q["title"], s.minutes,
                              terms={"quest": q["id"]}, key=q["id"])
        assert s.contract_here(local) and not s.contract_here(distant)
        b.save_player(p)
        with s.operation("audit") as op:
            fighter = Captive("Harlan", "outlaw", 6, "bandit", "e1", False)
            prisoner = s.make_prisoner("Harlan", "Wears brown.", named=True, fighter=fighter)
            s.enter("parth")
        assert op.state == "committed", s.last_failure
        guard = NPC(id="guard1", name="Marr", people="human", role="watch_captain", location="parth")
        b.save_npc(guard)
        st = b.load_place("parth")
        st.residents.append(guard.id)
        b.save_place(st)
        s.residents.append(guard)
        s.refresh_present()
        assert prisoner.id in {n.id for n in s.present}
        stub.plan = [dict(kind="hand_over", target=prisoner.id)]
        play(s, "I hand Harlan over to the watch.")
        assert [(a.kind, a.target) for a in s.line_plan] == [("hand_over", prisoner.id)]
        play(s, "#quests")
        p = g.reopen(False).player
        print("Hunts", [(q["title"], q["progress"]) for q in p.quests], [msg for _, msg in seen if "custody" in msg])
        assert [(q["id"], q["progress"]) for q in p.quests] == [(distant["id"], 1), (local["id"], 0)]


if __name__ == "__main__":
    try:
        hires()
        disguise()
        substituted_request()
        roadside()
        dungeon()
        wrong_person()
        captive_credit()
    finally:
        finish()
