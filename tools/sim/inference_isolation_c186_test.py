"""Overlapping local actor tasks keep their own optional reader, pending price and ordinary fallback."""
import asyncio
from contextlib import ExitStack, closing, nullcontext
from contextvars import ContextVar, copy_context
import sys
from unittest.mock import patch

sys.path.insert(0, ".")
import simlib
from engine import inventory, regard
from llm import outcome_reader
from scenes import inference_trial, purchase_declaration, world
from tools import outcome_adapter


class Stub(simlib.Stub):
    def a_AuditVerdict(self, request, kwargs):
        return {"matches": True, "reason": "The player is at the counter."}


class EndTrial(Exception):
    pass


actors = ("alder", "birch", "cedar", "dogwood")
lines = ("Sell me two sacks of flour.", "Sell me three trail rations.", "I contemplate the weather.", "I consider the sky.")
reader = Stub("warrior", 88)
reader.plan = [dict(kind="look")]
simlib.install(reader)
simlib.quiet_console()
inventory.RULES["verify_purchase_authority"] = True
current = ContextVar("test_actor")
calls = []


def controlled_read(text, frame):
    calls.append((current.get(), frame["actor"], text))
    i = actors.index(frame["actor"])
    _, refs = outcome_reader.menu(frame)
    target = next(k for k,r in refs.items() if r["kind"] == "goods" and r["id"] == ("flour" if i == 0 else "trail_ration"))
    listener = next(k for k,r in refs.items() if r["kind"] == "person" and r["id"] == refs[target]["seller"])
    deed = dict(words=text, who="self", timing="now", effect="acquire" if i < 2 else "other",
                target=target, listener=listener, amount=2 if i == 0 else 3, condition="", price_words="")
    return outcome_reader.OutcomeReading(deeds=[deed]), refs


async def interleave(scenes, records):
    ready = [asyncio.Event() for _ in actors]
    play = [asyncio.Event() for _ in actors]
    done = [asyncio.Event() for _ in actors]
    release = [asyncio.Event() for _ in actors]

    async def act(i):
        current.set(actors[i])
        scope = outcome_adapter.installed(scenes[i], lines[i], records[i], "outcomes", recover_checkout=i < 2) if i < 3 else nullcontext()
        try:
            with scope:
                enrolled = inference_trial.current(scenes[i], lines[i])
                assert bool(enrolled) == (i < 3)
                assert inference_trial.current(scenes[(i + 1) % len(actors)], lines[i]) is None
                assert inference_trial.current(scenes[i], "Something else.") is None
                ready[i].set()
                await play[i].wait()
                scenes[i].play(lines[i])
                done[i].set()
                await release[i].wait()
                if i == 2:
                    raise EndTrial()
        except EndTrial:
            pass
        finally:
            ready[i].set()
            done[i].set()
        assert inference_trial.current(scenes[i], lines[i]) is None

    tasks = []
    for i in range(len(actors)):
        tasks.append(asyncio.create_task(act(i)))
        await ready[i].wait()
    for i in (3, 0, 2, 1):
        play[i].set()
        await done[i].wait()
        release[i].set()
        await tasks[i]


with ExitStack() as stack:
    games, scenes = [], []
    records = [[] for _ in actors]
    for i, name in enumerate(actors):
        game = stack.enter_context(closing(simlib.campaign("inference_isolation_" + name, seed=88, location="trading_square", minutes=120)))
        ws = game.scene
        who = ws.player_of(ws.acting)
        who.character.id, who.character.coins = name, 550
        game.store.save_player(who)
        ws.enter("trading_square")
        partner = next(n for n in ws.present if n.role == "baker")
        regard.meet(partner, name, ws.minutes)
        game.store.save_npc(partner)
        ws.partner = partner
        games.append(game)
        scenes.append(ws)
    stack.enter_context(patch.object(outcome_reader, "read", controlled_read))
    stack.enter_context(patch.object(purchase_declaration, "read_declaration", return_value=None))
    original_generate, original_inspect = world.generate, purchase_declaration.inspect
    asyncio.run(interleave(scenes, records))
    assert calls == [(actors[i], actors[i], lines[i]) for i in (0, 2, 1)], calls
    assert world.generate is original_generate and purchase_declaration.inspect is original_inspect
    assert records[3] == [] and records[2][0]["origin"] == "ordinary_fallback"
    for i, game in enumerate(games):
        ws = game.reopen(opening=False)
        assert ws.acting == actors[i] and ws.player_of(ws.acting).character.coins == 550
        choice = (game.store.load_question(ws.acting) or {}).get("data", {}).get("purchase_choice")
        if i < 2:
            assert (choice["actor"], choice["key"], choice["count"]) == (actors[i], ("flour","trail_ration")[i], (2,3)[i])
            assert records[i][0]["checkout_recovery"]["status"] == "confirmation_proposed"
        else:
            assert not choice

    async def inherited_request_check():
        ws, line = scenes[0], lines[0]
        async def separate_request():
            return inference_trial.current(ws, line)
        with inference_trial.use(ws, line, object()):
            assert await asyncio.create_task(separate_request()) is None

    asyncio.run(inherited_request_check())
    ws, line = scenes[0], lines[0]
    with inference_trial.use(ws, line, object()):
        earlier = copy_context()
        parent = inference_trial.current(ws, line)
        try:
            with inference_trial.use(ws, line, object()):
                assert inference_trial.current(ws, line) is not parent
                raise EndTrial()
        except EndTrial:
            pass
        assert inference_trial.current(ws, line) is parent
    assert earlier.run(inference_trial.current, ws, line) is None
print("PASS four overlapping actor tasks, two distinct persisted checkouts, ordinary fallback and exception cleanup")
