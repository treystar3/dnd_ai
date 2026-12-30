"""(f1087) A question that a look about would answer, read as the question and the search in one, is searched. On a hunt "where the
ground's soft, any tracks?" was read as words to the companion and a search, the audit took two steps for two requests, its compare
said the search was not asked for, and only the talk was left: nothing was ever looked for, in every recorded reading but one. The class
is one line that only asks, whose every word is the talk's, with a search beside it: two readings of the same words, not two intents.
Held here:
- such a reading is not sent to the audit, whatever is hunted, whoever hears it, whichever step comes first;
- a search that is no hunt (a plant, a person, a town), a question with no question mark or put to someone by name or as "you", a
  statement, a line that says more than it asks, a talk that holds only some of the line, any other deed beside the talk, a third step
  and a step with force are audited as before, and the other flags are raised as before;
- played: the search is done and finds the pack in her wood, and a contract's own quarry elsewhere, with the audit ready to take it away;
- a line read as a question alone is a question alone: no search, no minute of one gone.
Run: python tools/sim/asked_and_looked_1087_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools/sim")
from maren_day import INN, WOOD, check, finish, game, stub, to_wood
from engine import encounters, intent_audit as ia, mentor
from llm.contracts import ActionIntent as A

SIT = ia.Situation(present={"w1": "Edda Marsh", "hire:h1": "Bram Voss"}, place="the Greywood", game=lambda step, line: True, calls=lambda line: line.startswith("Edda"))
TAME = ia.Situation(present=SIT.present, place="the Tilted Plough", game=lambda step, line: False)


def audited(text, *plan):
    return "multi_intent" in ia.risk_flags(text, list(plan), SIT)


def both(text, who="w1", seek="tracks", speech=None, **more):
    return A(kind="talk", target=who, speech=text if speech is None else speech), A(kind="search", seek=seek, **more)


# ---- one thing said, read both ways
for text, who, seek in (("where the ground's soft, any tracks?", "w1", "tracks"), ("Can I see any boars?", "", "boars"), ("any deer about?", "w1", "deer"),
                        ("Is there a bear's trail here? Any droppings?", "hire:h1", "bear"), ("any prints by the marsh?", "w1", "prints")):
    check(f"{text!r}, read as asked and as looked for, is not two intents to check", not audited(text, *both(text, who, seek)))
q = "any tracks?"
check("...whichever of the two is read first", not audited(q, *reversed(both(q))))
check("...and with the speech's quotes, capitals and spaces its own", not audited('  Any  tracks? ', *both("x", speech='"any tracks?"')))

# ---- everything else is audited as before
check("a question put to someone by name is theirs to answer", audited("Edda, any tracks?", *both("Edda, any tracks?")))
for line in ("Can you see any wolves?", "can you find their tracks?", "any sign of them, do you think?"):
    check(f"{line!r}, asked of whoever is there, is theirs to answer", audited(line, *both(line)) and audited(line, *both(line, "hire:h1")))
for line in ("where the ground's soft look for tracks", "When we find them, stay behind me.", "can I see any wolves"):
    check(f"{line!r}, with no question mark, is checked", audited(line, *both(line)))
check("a search that is no hunt is checked", "multi_intent" in ia.risk_flags(q, list(both(q)), TAME))
check("a statement is checked", audited("keep my eyes on the ground and look for tracks", *both("keep my eyes on the ground and look for tracks")))
line = "Are we near? I look for tracks."
check("a line that says more than it asks is checked", audited(line, *both(line)))
check("a talk that holds only some of the line is checked", audited("Are we near? Any tracks?", *both("", speech="Any tracks?")))
for line in ("I go in. any tracks?", "I walk over, any tracks?", "I kneel by the mud, any prints?", "Is that a print? I walk over, any tracks?"):
    check(f"{line!r}, which tells a deed, is checked", audited(line, *both(line)) and audited(line, *both(line, speech="any tracks?")))
check("a talk with no words is checked", audited(q, *both(q, speech="")))
for kind in ("move", "attack", "buy", "wait", "forage", "look", "give"):
    check(f"a question with a {kind} beside it is checked", audited(q, A(kind="talk", target="w1", speech=q), A(kind=kind)))
check("a third step is checked", audited(q, *both(q), A(kind="wait")))
check("a search with force is checked", audited(q, *both(q, force=True)))
check("a talk with force is checked", audited(q, A(kind="talk", target="w1", speech=q, force=True), both(q)[1]))
check("two searches are checked", audited(q, A(kind="search", seek="tracks"), A(kind="search", seek="wolves")))
pay = "can I find 5 gold here?"
check("the other flags are raised as before", "money_context" in ia.risk_flags(pay, list(both(pay)), SIT) and not audited(pay, *both(pay)))

# ---- played, with an audit that takes the search away when it is asked
READ, ASKS = [[]], []
stub.a_AuditMeaning = lambda u, k: (ASKS.append("meaning"), {"meaning": "They ask whether there are any tracks."})[1]
stub.a_AuditVerdict = lambda u, k: (ASKS.append("compare"), {"matches": False, "reason": "The plan adds an action (searching) that the player did not ask for."})[1]
stub.a_ActionPlan = lambda u, k: {"actions": READ[0] if not ASKS else READ[0][:1]}


def played(ws, text, *steps):
    READ[0], was = list(steps), ws.minutes
    ASKS.clear()
    ws.play(text)
    return ws.minutes - was


def talk(text, who=""):
    return {"kind": "talk", "speech": text, **({"target": who} if who else {})}


taught = stub.__class__.a_ActionPlan
stub.a_ActionPlan, mine = (lambda u, k: taught(stub, u, k)), stub.a_ActionPlan
g, ws = game("asked_and_looked_1087")
to_wood(ws)
stub.a_ActionPlan = mine
for seek, line, want in (("tracks", "any tracks?", True), ("wolves", "any wolves?", True), ("", "any tracks?", True), ("a bear", "a bear?", True), ("silverleaf", "any silverleaf?", False),
                         ("Osric", "is Osric about?", False), ("mushrooms", "any mushrooms?", False), ("the innkeeper", "is the innkeeper here?", False),
                         ("the captain", "is the captain near?", False), ("the guard", "any sign of the guard?", False)):
    check(f"in a wood, a search for {seek or 'what the line says'!r} is {'' if want else 'not '}a hunt", ws.seeks_game(A(kind="search", seek=seek), line) is want)
her = mentor.M["npc"]["name"].split()[0]
check("a line that opens on her name is put to her, and one that only asks is not", ws.calls_someone(f"{her}, any tracks?") and not ws.calls_someone("any tracks?"))
text = "where the ground's soft, any tracks?"
gone = played(ws, text, talk(text, "maren"))
check("a line read as a question alone is answered, and nothing is searched", ws.combat is None and gone < encounters.E["search_minutes"], (gone, ASKS))
played(ws, text, talk(text, "maren"), {"kind": "search", "seek": "tracks"})
check("asked and looked for in her wood: the search is done, and the pack is found", ws.combat is not None and not ASKS, ASKS)
g.close()

boar = {"id": "q1", "letter": "A", "kind": "hunt", "title": "Hunt 2 boars in the Greywood", "creature": "boar", "place": WOOD, "count": 2, "progress": 0, "coins": 10}
g, ws = game("asked_and_looked_1087_b", location=WOOD, mentor={"stage": "done", "paid": 0, "troll_done": True}, quests=[boar])
text = "is there any sign of the boars?"
gone = played(ws, text, talk(text), {"kind": "search", "seek": "boars"})
check("...and with no mentor, on another hunt: the search is done, in a search's time", gone >= encounters.E["search_minutes"] and not ASKS, (gone, ASKS))
ws.enter(INN)
check("in an inn no search is a hunt", not ws.place.danger and not ws.seeks_game(A(kind="search", seek="wolves"), "any wolves?"))
g.close()
finish()
