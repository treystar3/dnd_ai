"""(c101) A spoken job and the action that earns its wage must describe the same agreement."""
import sys

sys.path.insert(0, ".")
import simlib
from engine import routines
from scenes.work_actions import _work_chosen, offer_open

stub = simlib.Stub("warrior", 7)
simlib.install(stub)
simlib.quiet_console()
routines.away = lambda *args: False
game = simlib.campaign("wage_agreement_c101", location="guild_house", minutes=600)
ws = game.scene
ws.enter("guild_house")
employer = next(n for n in ws.present if n.role not in ("guild_clerk", "guild_master"))


def speak(line, reply, **fields):
    stub.plan = [{"kind": "talk", "target": employer.id, "speech": line}]
    stub.reply_extra = {"speech": reply, **fields}
    ws.turn(f'I say, "{line}"')


def act(line, target):
    stub.plan = [{"kind": "work", "target": target, "summary": "do the offered work"}]
    ws.turn(line)


def job():
    return offer_open(game.store, employer, ws.acting)


def cash():
    return ws.player_of(ws.acting).character.coins


def worked():
    return len(game.store.journal_tail(50, kind="worked"))


task = {"task": "stack the firewood", "minutes": 60, "pay": 20}
other_task = {"task": "sort the pottery", "minutes": 120, "pay": 50}
for words in ("I take the job posting off the wall.", "I have the job description in hand.", "I help myself to the till.",
              "I ask my friend to sort the pottery.", "I will not clean the tools and sort the pottery.",
              "I sort the paperwork beside the pottery.",
              'I offer, "I will haul your slag if you let me have that shirt."'):
    assert not _work_chosen(words, other_task), words
for words in ("I help sort the pottery.", "I roll up my sleeves and sort the pottery.", "I'll do the work."):
    assert _work_chosen(words, other_task) == "paid", words
assert _work_chosen("I work alongside the potter for free.", other_task) == "help"
assert _work_chosen("I step up to the bellows beside her and start working the lever, giving her a free hand at the anvil, "
                    "hoping she lets me have the copper chain shirt off the rack for the help.", None) == "help"
speak("How much to have this bench repaired?", "I can repair the bench. My work costs twenty copper.", offers_work=task)
assert job() is None, "The seller's price created a wage job"
speak("Where do I put the money?", "Put the copper on the counter when you finish the paperwork.")
assert job() is None
speak("May I do something for you?", "Could you stack the firewood as a favor? I cannot pay you.", offers_work=task)
assert job() is None
speak("How much does the shift pay?", "I'll pay you five silver to stack the firewood for an hour.", offers_work=task)
assert job() is None, "The game booked a different wage than the one the worker heard"
assert not any("five silver" in words for _, words in ws.convo)
casks = {"task": "scrub the empty casks", "minutes": 30, "pay": 30}
speak("Is there any work for me?", "I scrub the empty casks myself. You can watch if you like.", offers_work=casks)
assert job() is None, "The employer doing their own work created an offer"
speak("Can you give me work?", "Glad to meet you. Scrub the empty casks for thirty copper. Half an hour should do.", offers_work=casks)
assert job() is None and not any("thirty copper" in words for _, words in ws.convo)
speak("What do you charge?", "I scrub the empty casks for ten copper. Half an hour should do.", offers_work=casks)
assert job() is None
speak("Can you give me work?", "Scrub the empty casks for ten copper. Half an hour should do.", offers_work=casks)
assert job() == {**casks, "pay": 10}, job()
speak("Do you have any work?", "Sort the pottery for two hours and I'll pay you twenty-five copper an hour.", offers_work=other_task)
assert job() == other_task, job()
speak("What do you charge?", "I can repair the bench. My work costs twenty copper.", offers_work=task)
assert job() == other_task
speak("Is there any paid work here?", "Stack the firewood for an hour and I'll pay you twenty copper.", offers_work=task)
assert job() == task, job()

ws = game.reopen(opening=False)
ws.enter("guild_house")
assert job() == task
before, deeds = cash(), worked()
first = ws.player_of(ws.acting)
second = simlib.stood_beside(ws, "another")
ws.store.save_player(second, second.character.id)  # (c342) Run the second worker's turn in their own saved row.
ws.player = second
with ws.store.character_rows(second.character.id) as present:
    assert present
    act("I'll take the job you offered.", employer.id)
assert worked() == deeds and second.character.coins == before
ws.player = first
assert job() == task
other = next(n for n in ws.present if n.id != employer.id)
for line, target in (("I tap the stack of paperwork.", employer.id), ("I will not stack the firewood.", employer.id),
                     ("How much to stack the firewood?", employer.id), ("I take the job.", "someone_absent"),
                     ("I take the job.", other.id)):
    minute = ws.minutes
    act(line, target)
    assert cash() == before and worked() == deeds and job() == task, (line, cash(), job())
    assert ws.minutes - minute < task["minutes"], line
act("I stack the firewood.", employer.id)
assert cash() == before + 20 and job() is None and worked() == deeds + 1
act("I take the job.", employer.id)
assert cash() == before + 20 and worked() == deeds + 1
other = next(n for n in ws.present if n.id != employer.id)
act("I help carry crates alongside you for free.", other.id)
assert cash() == before + 20 and worked() == deeds + 2
game.close()
print("PASS c101 spoken offer, work, and one payment across reload")
