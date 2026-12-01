"""What the customer asks and what they commit to doing have separate outcomes, including prices and elapsed time."""
import sys
from contextlib import closing
from unittest.mock import patch

sys.path.insert(0, ".")
import config
import simlib
from engine import obligations
from ui.gui.handoff import AcceptedInput


class Reader(simlib.Stub):
    def a_AuditMeaning(self, prompt, options):
        return {"meaning": "The speaker addresses the innkeeper."}

    def a_AuditVerdict(self, prompt, options):
        return {"matches": True}


def exercise(key, source, kinds, *, elapsed, wager=False, wage=False, offered=False, primary="talk", stake=None,
             replacement=False):
    r = Reader("warrior", 88)
    with simlib.install(r), closing(simlib.campaign("commit_" + key, seed=88, location="tilted_plough", minutes=120)) as game:
        ws = game.scene
        ws.opening()
        actor = ws.acting
        keeper = next(n for n in ws.present if n.role == "innkeeper")
        ws.partner = keeper
        if offered:
            obligations.open_(ws.store, "work", keeper.id, actor, "sweep the steps", ws.minutes,
                              dict(task="sweep the steps", pay=47, minutes=11))
        r.plan = [dict(kind=primary, target=keeper.id, speech=source)]
        if primary == "gamble":
            r.plan[0]["item"] = "900 copper"
        r.reply_extra = {"speech": "I can tell you how that works."}
        before = game.store.load_player(actor).character.coins
        req = AcceptedInput(source, key, source)
        assert game.store.input_outcomes.reserve(actor, key, source) == "accepted"
        if replacement:
            prepare = ws.prepare_step
            def substitute(i, plan, words):
                if i == 1:
                    with ws.store.exempt(), ws.store.transaction():
                        earlier = obligations.addressed(ws, "work", keeper, actor)
                        obligations.close(ws.store, earlier, "withdrawn", "replaced", ws.minutes, remember=False)
                        obligations.open_(ws.store, "work", keeper.id, actor, "carry a barrel", ws.minutes,
                                          dict(task="carry a barrel", pay=19, minutes=44))
                return prepare(i, plan, words)
            with patch.object(ws, "prepare_step", side_effect=substitute):
                ws.play(req)
        else:
            ws.play(req)
        receipt = game.store.input_outcomes.get(actor, key)
        ops = [op for op in receipt["operations"] if op["kind"].startswith("action:") and op["stood"]]
        assert [op["kind"].removeprefix("action:") for op in ops] == kinds, (key, getattr(ws,"repairs",[]), ops)
        page = game.store.recent_inputs(actor, None)[-1]["shown"]
        assert any(p["kind"]=="speech" and "I can tell you" in p["text"] for p in page) == ("talk" in kinds), (key,page)
        ws = game.reopen(opening=False)
        after = game.store.load_player(actor).character.coins
        assert game.store.meta.minutes == 120 + elapsed, (key, game.store.meta.minutes)
        if wage:
            assert after-before==47 and not simlib.offered(game.store,keeper.id,"work"), (key, before,after)
        elif wager:
            assert any(row.get("cause")=="wager" or row.get("kind") in {"paid","received"} for o in ops for row in o["rows"]), (key, ops)
            if stake:
                assert abs(after-before) in {stake, 2*stake}, (key, before, after, stake)
        else:
            assert after==before and (not offered or simlib.offered(game.store,keeper.id,"work")), (key,before,after)
        assert game.store.input_outcomes.reserve(actor, key, source)=="duplicate"
        ws.play(req)
        assert (game.store.load_player(actor).character.coins,game.store.meta.minutes)==(after,120+elapsed)


simlib.quiet_console()
cases = [
    ("risk", "Are the carts insured? I need that information before I take the job.", ["talk"], dict(elapsed=2,offered=True)),
    ("request", "Please explain the hours before I accept the work.", ["talk"], dict(elapsed=2,offered=True)),
    ("cards", "How many people play cards here? I am writing down the local customs.", ["talk"], dict(elapsed=2)),
    ("other", "Would you roll the dice to show me how the markings work?", ["talk"], dict(elapsed=2)),
    ("reported", 'My uncle used to shout “Deal me in!” when he came here.', ["talk"], dict(elapsed=2)),
    ("polite", "Would you deal me in, please?", ["gamble"], dict(elapsed=30,wager=True)),
    ("order", "I take the job now.", ["work"], dict(elapsed=11,wage=True,offered=True)),
    ("two", "Where should the broom go afterwards? I take the job now.", ["talk","work"], dict(elapsed=13,wage=True,offered=True)),
    ("reverse", "I take the job now. Which broom belongs to the inn?", ["work","talk"], dict(elapsed=13,wage=True,offered=True)),
    ("changed_offer", "Where should the broom go afterwards? I take the job now.", ["talk"], dict(elapsed=2,offered=True,replacement=True)),
    ("stake_before", "How much was yesterday's stake? Deal me in, please.", ["talk","gamble"], dict(elapsed=32,wager=True)),
    ("wrong_primary", "Could you explain how to play cards?", ["talk"], dict(elapsed=2,primary="gamble")),
    ("misread_condition", "If my friend arrives, I play cards.", [], dict(elapsed=0,primary="gamble")),
    ("other_payer", "My aunt wants to play cards while I look on.", [], dict(elapsed=0,primary="gamble")),
    ("two_amounts", "What could I buy with one silver? I play cards for twenty copper.", ["talk","gamble"], dict(elapsed=32,wager=True,primary="gamble",stake=20)),
    ("deferred", "If the courier returns, I take the job now.", ["talk"], dict(elapsed=2,offered=True)),
]
errors = []
with patch.object(config,"SPOKEN_COMMITMENTS",True,create=True):
    for name, words, kinds, options in cases:
        try:
            exercise(name,words,kinds,**options)
        except AssertionError as e:
            errors.append((name,str(e)[:220]))
        else:
            print("PASS",name,file=sys.__stdout__)
assert not errors, errors

