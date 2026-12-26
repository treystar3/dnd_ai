"""(f1036) A question about a game or a job, and a deed that waits on something, stay talk; taking one up is still that deed. The reader's
talk was turned into a stake or an hour's work by a word in it: "How many people play cards here? I am writing down the local customs."
Run: python tools/sim/asked_not_taken_up_1036_test.py"""
import sys
from contextlib import closing
sys.path.insert(0, ".")
import simlib
from engine import obligations
from scenes.work_actions import _work_chosen

INN = "tilted_plough"
CASES = [              # (the line, the deed it is, the words and the summary the reader gave when not the line's own)
    ("How many people play cards here? I am writing down the local customs.", "talk"),
    ("how many people play cards here", "talk", "How many play here?", "Asking the innkeeper how many people play cards"),
    ("Is a game of dice allowed in here? My last inn forbade it.", "talk"),
    ("Tell me what happens when they roll dice at the back table.", "talk"),
    ("Are the carts insured? I need that information before I take the job.", "talk"),
    ("What does it pay to do that job? Help me understand.", "talk"),
    ("If the courier returns, I take the job now.", "talk"),
    ("Where can I play cards after dark? I am new here.", "talk"),
    ("I hear you play cards here.", "talk"),
    ("I don't play cards.", "talk"),
    ("Can I still do the job? I'm keen.", "talk"),
    ("Shall we play some dice?", "gamble"),
    ("Fancy a game of dice?", "gamble"),
    ("Who wants to play cards?", "gamble"),
    ("Let's play cards, shall we?", "gamble"),
    ("I'll play dice with you, how much is the stake?", "gamble"),
    ("A game of dice, friend?", "gamble"),
    ("I'd like to play cards, if that's all right?", "gamble"),
    ("I'd like to know how often people play cards?", "talk"),
    ("What do you say to a game of dice?", "gamble"),
    ("I won't play cards.", "talk"),
    ("I can't play cards, I have no head for it.", "talk"),
    ("Why don't we play some dice?", "gamble"),
    ("How many people want to play cards here?", "talk"),
    ("Can we play cards for a silver? I've got coin.", "gamble"),
    ("Is gambling allowed here? My last inn forbade it.", "talk", "Is gambling allowed here?", "Asking about a game of dice"),
    ("If there is a seat free, deal me in.", "gamble"),
    ("Do you have a free chair? Deal me in.", "gamble"),
    ("Would you deal me in, please?", "gamble"),
    ("Let's play cards for a silver.", "gamble"),
    ("What is the news? I'll take the job.", "work"),
    ("Tell me where to start and I'll take the job.", "work"),
    ("Is it still open? I’ll take it.", "work", "Is it still open? I’ll take it.", "Agreeing to take the job"),
    ("Is it still open? I accept.", "work", "Is it still open? I accept.", "Agreeing to take the job"),
    ("Is it still open? I take it.", "work", "Is it still open? I take it.", "Agreeing to take the job"),
    ("Is it still open? Let me sweep the steps.", "work", "Is it still open? Let me sweep the steps.", "Agreeing to do the job"),
    ("What must I do for the job? Help me understand.", "talk", "What must I do? Help me understand.", "Asking what to do before I do the job"),
    ("do the job", "work"),
]
for words, work in (("I'll help us get the harvest in.", "help"), ("Let me help us both.", "help"), ("Help me understand.", ""), ("Help me, please.", ""),
                    ("Then, help me understand.", ""), ("Help me\u2026 please.", "")):
    assert _work_chosen(words, None) == work, words
stub = simlib.Stub("warrior", 1036)
with simlib.install(stub):
    simlib.quiet_console()
    for n, (line, deed, *read) in enumerate(CASES):
        speech, summary = read or (line, "")
        with closing(simlib.campaign(f"asked_1036_{n}", location=INN, minutes=600)) as game:
            ws = game.scene
            ws.opening()
            host = next(p for p in ws.present if p.role == "innkeeper")
            ws.partner = host
            obligations.open_(ws.store, "work", host.id, ws.acting, "sweep the steps", ws.minutes, dict(task="sweep the steps", pay=47, minutes=11))
            stub.plan = [dict(kind="talk", target=host.id, speech=speech, summary=summary)]
            coins, began = ws.player.character.coins, ws.minutes
            ws.play(line)
            done = [op["kind"] for op in ws.store.load_operations()["ops"] if op["kind"].startswith("action:")]
            assert not ws.last_crash and done == [f"action:{deed}"], (line, deed, done, ws.last_failure)
            if deed == "talk":
                assert ws.player.character.coins == coins and ws.minutes - began < 10, (line, ws.minutes - began)
print("ALL PASS: a deed asked about stays talk, and one taken up is done")
