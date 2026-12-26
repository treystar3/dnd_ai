"""(f991) Companions hear what the party just said. A line a hire said unasked (the party's talk on arriving, a view on a deed, a small
thing asked of the player, someone joining in, a cry in a fight) was shown on the page and kept in no one's short log. Asked "What do you
mean by that?" straight after, the one who had said it was sent a request without the line, and so was everyone who had stood by.
Held here, by the request the next answer is asked with (its WHAT WAS SAID LATELY), not by the store alone: after two of them talk, both
lines, for the one asked and for the other; after a request, the request, and once the player has answered it (a yes that is paid for, a
no, a yes without the coin), the answer and any words the line shown gave the one who asked; after a view on a deed and after someone
joins in, those words, for all who stood there; after six lines at once, all six. Not heard: a secret, by anyone but the one who told it;
what is said to some of them, by one left out; a cry in a fight, by one who lies unconscious. Only words are kept, never the gesture shown
with them; a line is kept once, though the party's talk is asked outside its operation and the operation run again; one that does not
stand leaves nothing; the log keeps its window.
Run: python tools/sim/companions_hear_991_test.py"""
import contextlib
import io
import random
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 7)
simlib.install(stub)
shown = simlib.quiet_console()
import ui.console as uc
uc.put("status_block", lambda *a, **k: None)
uc.put("combat_state", lambda *a, **k: False)
from engine import banter, brief, combat, quirks
from llm.gateway import LLMError
from services.fight import FightService, RoundOutcome

bad = []


def page(text="", speaker="", **k):
    """What the page shows under a name: (words, what they do), a bracketed paragraph being a gesture."""
    paras = [p for p in text.split("\n") if p.strip()]
    shown.append(("say", " ".join(p for p in paras if not quirks.acted(p)), speaker, " ".join(p for p in paras if quirks.acted(p))))


uc.put("say", page)
uc.put("dialogue", lambda before, speaker, speech, after: page(speech, speaker))


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


BN, DIRECTOR = banter.B["banter"], banter.B["banter"]["director"]
BN.update(chance=100, cooldown=0)                        # they talk whenever they may


def speakers(n: int) -> None:
    """How many of those with something to say get the floor (who they are is director_test's)."""
    DIRECTOR.update(first=-999 if n else 999, second=-999 if n > 1 else 999, third=-999 if n > 2 else 999)


def hire(i, name, role, temper, motive="glory", bond=15):
    m = {"id": f"h{i}", "name": name, "role": role, "level": 3, "rank": "F", "permanent": True, "temper": [temper], "motive": motive,
         "line": "will not take from the poor", "bond": bond, "memories": [], "said": [], "talk": [], "blurb": "a hired hand", "details": []}
    quirks.roll(m, random.Random(i))
    m["quirks"].update(voice="plain", flaw="", likes="gambling", dislikes="gambling")
    return m


BRAM, ISEL, TAVI = "Bram Hollin", "Isel Varn", "Tavi Fell"
ANSWERS = ["Ask me on the road.", "Nothing you need to carry.", "Leave it for tonight.", "You heard the whole of it.", "It's an old story.",
           "Give me a moment with that.", "Later, when it's quiet.", "There isn't much more to tell.", "Watch and you'll see.", "Same as before."]
ASKED, UNASKED = [], {}                                  # the requests for a hire's words; the words planted for a line said unasked


def companion(u, k):
    first = next(m["content"] for m in k["messages"] if m["role"] == "user")
    ASKED.append(first)
    for mark, words in UNASKED.items():
        if mark in first:
            return {"speech": words}
    return {"speech": ANSWERS[len(ASKED) % len(ANSWERS)]}


stub.a_CompanionReply = companion


def begin(name, location, *party):
    """A campaign of its own with these hires along; `game`, `ws` and `store` are its."""
    global game, ws, store
    game = simlib.campaign(name, seed=7, minutes=700, location=location)
    ws, store = game.scene, game.store
    ws.enter(location)
    ws.player.party, ws.player.party_mode, ws.player.party_relations = list(party), "with", {}
    store.save_player(ws.player)


def play(line, *plan):
    """A line typed at the prompt, read as `plan`."""
    ASKED.clear()
    shown.clear()
    stub.plan = [dict(p) for p in plan]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            ws.play(line)
    finally:
        stub.plan = None


def moment(fn):
    """One of the companions' own moments as a line's end runs it: an operation, run again once the model has answered outside it."""
    ASKED.clear()
    shown.clear()
    return ws.asked_operation("tail", "", lambda op: fn(), world=True)[0]


def lately(request) -> list[str]:
    """What a request tells a hire was said lately, line by line."""
    body = request.split("WHAT WAS SAID LATELY:", 1)[-1] if "WHAT WAS SAID LATELY:" in request else ""
    return [ln.strip() for ln in body.split("\n\n", 1)[0].split("\n") if ln.strip()]


def told(who, line) -> list[str]:
    """The player puts `line` to a hire, by name, and no one joins in: what that hire's request says was said lately."""
    speakers(0)
    name = by(who)["name"]
    play(f'I say to {name.split()[0]}, "{line}"', dict(kind="talk", target=f"hire:{who}", speech=line))
    answered = [row[2] for row in shown if row[0] == "say"]
    return lately(ASKED[0]) if ASKED and answered == [name] else [f"(answered by {answered})"]


def talk(who) -> list:
    """A hire's short log, as the save holds it."""
    return [tuple(r) for r in next(m for m in store.load_player().party if m["id"] == who).get("talk", [])]


def by(who) -> dict:
    return next(m for m in ws.player.party if m["id"] == who)


def forget():
    """Everyone's short log emptied, and no one spoken with lately: each part begins from nothing said."""
    for m in ws.player.party:
        m["talk"], m["said"] = [], []
        m.pop("convo", None)
        m.pop("since_gesture", None)
    ws._hire_last = ws._chimed = None
    store.save_player(ws.player)


def said_by(name) -> list[str]:
    """The words the page showed under a hire's name."""
    return [row[1] for row in shown if row[0] == "say" and row[2] == name]


# ---- two companions talk on arriving, and one is asked about it (the case that found it)
begin("companions_hear_991", "trading_square", hire(1, BRAM, "fighter", "blunt"), hire(2, ISEL, "priest", "gentle"))
forget()
LINES = {BRAM: "The bridge keeper owes me a favour.", ISEL: "Then call it in before the river rises.", TAVI: "I'd sooner swim."}
GESTURES = {BRAM: "rubs his jaw"}
stub.exchange = lambda names, first: [{"speaker": n, "text": LINES[n], "gesture": GESTURES.get(n, "")} for n in names]
speakers(2)
ws._banter_loc, ws._banter_last = "elsewhere", -10 ** 9
runs, among = [], ws.talk_among
ws.talk_among = lambda *a, **k: (runs.append(1), among(*a, **k))[1]
play("I look around.", {"kind": "look"})
del ws.talk_among
check("(the two talk on arriving, on the page)", said_by(BRAM) == [LINES[BRAM]] and said_by(ISEL) == [LINES[ISEL]], shown)
check("(...one of them with a gesture)", any(r[0] == "say" and r[2] == BRAM and r[3] for r in shown), shown)
check("(...and the line's end ran again once the model had answered)", len(runs) > 1, runs)
said = [(row[2].split()[0], row[1]) for row in shown if row[0] == "say"]
check("each line is kept once for each of them, as the page showed it and in its order, the gesture left out", talk("h1") == talk("h2") == said and len(said) == 2,
      (talk("h1"), talk("h2"), said))
two = [": ".join(row) for row in said]
got = told("h2", "What do you mean by that?")
check("asked what she meant, Isel is told both lines were said", got == two, got)
got = told("h1", "What favour?")
check("...and Bram, asked about the favour, is told both, and what was said since", got[:2] == two and len(got) == 4 and got[2].startswith("Player (to Isel): "), got)

# ---- one asks a small thing of the player, and is answered
def asks(who, motive) -> str:
    """One of them asks the small thing their motive has them ask, as a line ends: what they said, as a request tells it."""
    forget()
    by(who).update(motive=motive, bond=40)
    by(who)["quirks"].update(errand="", told=2, target="a man called Ferris Vane")
    by(who)["quirks"].pop("errand_day", None)
    store.save_player(ws.player)
    ws._quirk_loc = "elsewhere"
    play("I look around.", {"kind": "look"})
    words = said_by(by(who)["name"])
    return f"{by(who)['name'].split()[0]}: {words[0] if len(words) == 1 else '?'}"


def fails():
    raise LLMError("an operation that does not stand")


want = asks("h1", "coin")
check("(Bram asks an advance on his pay)", "advance" in want, shown)
got = told("h1", "What do you need it for?")
check("asked what it is for, Bram is told what he asked", got == [want], got)
got = told("h2", "What did he want just now?")
check("...and Isel, who stood by, is told it too", got[:1] == [want], got)
COIN = quirks.Q["errands"]["coin"]
FAIR = "Bram: " + COIN["no_line"].split('"')[1]             # the words the line shown gives him when he goes without
for what, line, coins, then in (("a yes that is paid for", "Yes, take it.", COIN["cost"], ("yes", 0, [])), ("a no", "Not today.", COIN["cost"], ("no", COIN["cost"], [FAIR])),
                                ("a yes without the coin", "Yes, take it.", COIN["cost"] - 1, ("no", COIN["cost"] - 1, [FAIR]))):
    want = asks("h1", "coin")
    ws.player.character.coins = coins
    store.save_player(ws.player)
    play(line)
    check(f"({what}: the game takes it so)", (by("h1")["quirks"]["errand"], ws.player.character.coins) == then[:2], shown)
    since = [want, f"Player: {line}", *then[2]]
    got = told("h1", "How is your arm?")
    check(f"{what}, given to Bram, is in the next thing he is asked with{', and what he said to it' if then[2] else ''}", got == since, got)
    got = told("h2", "How is his arm?")
    since[1] = f"Player (to Bram): {line}"
    check("...and in what Isel is asked with, who stood by, as said to him", got[:len(since)] == since, got)
want = asks("h1", "coin")
play("No.")
ANSWERS[:], kept_answers = ["No."], list(ANSWERS)
got = told("h2", "Did you know he would ask?")
ANSWERS[:] = kept_answers
check("the player's own 'No.' to Bram is no other companion's line: Isel may answer with a plain 'No.', and is asked once", len(ASKED) == 1 and said_by(ISEL) == ["No."],
      (len(ASKED), said_by(ISEL), got))
game.close()

# ---- a request of another kind, in the guild hall, twice: the second time the line shown has words of hers in it (planted), the answer is
# typed in brackets, and an operation between the two did not stand, so the scene has read the party again
begin("companions_hear_991_guild", "guild_house", hire(1, BRAM, "fighter", "blunt"), hire(2, ISEL, "priest", "gentle"))
REVENGE = quirks.Q["errands"]["revenge"]
for line, planted in (("Sure, let's go and ask about Ferris Vane.", ""), ("(Yes.)", "Nobody here knows the name.")):
    want = asks("h2", "revenge")
    if planted:
        REVENGE["yes_line"] = f'{{name}} comes back from the desk. "{planted}"'
        check("(an operation between the two does not stand)", moment(fails).state == "rolled_back" and ws._errand[0] is not by("h2"), ws._errand)
    play(line)
    check("(she asks after a name, and goes to the clerk)", "Ferris Vane" in want and any(row[0] == "narrate" and row[1].startswith("Isel ") for row in shown), (want, shown))
    since = [want, f"Player: {line}"] + ([f"Isel: {planted}"] if planted else [])
    got = told("h2", "Are you content?")
    check(f"a yes to it is in the next thing she is asked with, {'and her words' if planted else 'and no words made up for her'}", got == since, got)
    got = told("h1", "Is she content?")
    since[1] = f"Player (to Isel): {line}"
    check("...and in what Bram is asked with, as said to her", got[:len(since)] == since, got)
game.close()

# ---- a secret is told to the player alone
begin("companions_hear_991", "trading_square", hire(1, BRAM, "fighter", "blunt"), hire(2, ISEL, "priest", "gentle"))
forget()
SECRET = "I owe a boatwright for a net I lost."
by("h2").update(bond=40, secrets=[SECRET])
by("h2")["quirks"]["told"] = 0
UNASKED["you have decided to tell the player this"] = "There's a boatwright I still owe, for a net I lost."
moment(lambda: ws.rest_quirks(False))
UNASKED.clear()
secret = said_by(ISEL)
check("(Isel tells the player a secret at a rest)", len(secret) == 1 and "boatwright" in secret[0], shown)
check("a secret is in nobody else's log", talk("h1") == [], talk("h1"))
got = told("h2", "What do you mean by that?")
check("...the one who told it is told she did", got == [f"Isel: {secret[0] if secret else '?'}"], got)
got = told("h1", "What did she just say?")
check("...and it is nowhere in the other's request", got[0].startswith("Player (to Isel): ") and "boatwright" not in ASKED[0], got)

# ---- the player walks past someone in need, and one of them says what they think of it
ws.player.party.append(hire(3, TAVI, "rogue", "wary"))
forget()
speakers(1)
ws.player.party.append({"id": "npc_orla", "name": "Orla Finch", "role": "fighter", "level": 3, "blurb": "a farmer who came to stand with you", "event": "th1"})
UNASKED["in front of you, and you"] = "That's one more for the ditch, then."
moment(lambda: ws.need_deed("pass_by"))
UNASKED.clear()
check("one who is along for a single fight and is no hire is given no log", "talk" not in by("npc_orla"), by("npc_orla"))
ws.player.party.remove(by("npc_orla"))
view = [(n.split()[0], w) for n in (BRAM, ISEL, TAVI) for w in said_by(n)]
check("(one of the three says what they think of it)", len(view) == 1, shown)
view = ": ".join(view[0] if view else ("?", "?"))
for who in ("h1", "h2", "h3"):
    got = told(who, "Did I do wrong?")
    check(f"a view on a deed is known to all who stood there: {by(who)['name'].split()[0]}", got[:1] == [view], got)
forget()
speakers(3)
LINES.update({BRAM: "We've a road to walk.", ISEL: "She had a child with her.", TAVI: "Nobody saw a thing."})
moment(lambda: ws.need_deed("pass_by"))
got = told("h3", "What did the others say?")
check("...and when all three say so to each other, all three lines are", sorted(got) == sorted(f"{n.split()[0]}: {w}" for n, w in LINES.items()), got)

# ---- someone joins in what the player said to another
JOINS = "Count me in, whatever it is."
stub.overheard = lambda u: {"about": [], "party": True, "weight": "light"}
for left_out in ("", "h3"):                              # said in front of all three; then to Bram, in front of Isel alone
    forget()
    speakers(1)
    UNASKED["You were listening, and you join in"] = JOINS
    store.meta.turn += 1
    if left_out:
        moment(lambda: ws.hire_talk(by("h1"), "We go at first light.", audience=("hire:h1", "hire:h2"), recipients=("hire:h1",)))
    else:
        play('I say to Bram, "We go at first light."', dict(kind="talk", target="hire:h1", speech="We go at first light."))
    UNASKED.clear()
    joined = next((n for n in (ISEL, TAVI) if JOINS in said_by(n)), "?")
    check(f"(one of the others joins in{', and it can only be Isel' if left_out else ''})", joined == ISEL or joined == TAVI and not left_out, shown)
    kept = {who: [r for r in talk(who) if r[1] == JOINS] for who in ("h1", "h2", "h3")}
    check("who joined in is known to " + ("those it was said in front of, and one left out has nothing new" if left_out else "the one spoken to and to all who listened"),
          all(kept[who] == [(joined.split()[0], JOINS)] for who in kept if who != left_out) and (not left_out or talk(left_out) == []), kept)
    got = told("h1", "What did they say?")
    check("...and the one spoken to has it in the next request", got[-1:] == [f"{joined.split()[0]}: {JOINS}"], got)
stub.overheard = None

# ---- a grave moment in front of two of them: one has words for it, the other only a gesture, and the third lies unconscious
forget()
speakers(2)
LINES[BRAM] = "Don't look at it."
GESTURES.clear()
stub.exchange = lambda names, first: [{"speaker": n, "text": LINES[n] if n == BRAM else "", "gesture": "" if n == BRAM else "covers her mouth"} for n in names]
moment(lambda: ws.party_moment("They have just found a family chained in the cellar, long dead.", "heavy", None, "what was in the cellar", exclude=("h3",)))
check("(Bram speaks, Isel only covers her mouth)", said_by(BRAM) == [LINES[BRAM]] and any(r[0] == "say" and r[2] == ISEL and r[3] and not r[1] for r in shown), shown)
check("the words are kept, and a gesture alone is no line of anyone's", talk("h1") == talk("h2") == [("Bram", LINES[BRAM])], (talk("h1"), talk("h2")))
check("...and the third, who was not there to hear, has nothing new", talk("h3") == [], talk("h3"))

# ---- what does not stand, and what does not end
stub.exchange = lambda names, first: [{"speaker": n, "text": next(NEW), "gesture": ""} for n in names]
FRESH = ["Mind the puddle.", "My boots are done for.", "Somebody is baking.", "Smells like rain to me.", "That dog followed us in.", "He likes your sausage.",
         "I slept badly.", "You snored well enough.", "Prices went up again.", "They always do by harvest.", "Who's on first watch?", "Not me, I had it last.",
         "Keep your purse close.", "It's lighter than you think.", "Those bells are off by an hour.", "The sexton drinks.", "I miss proper bread.", "I miss proper beds."]
NEW = iter(FRESH * 9)
ALL = ("h1", "h2", "h3")
before = {who: talk(who) for who in ALL}


def undone():
    ws.party_banter(ws.banter_crew())
    raise LLMError("the model failed after they had talked")


op = moment(undone)
check("talk that was rolled back is in nobody's log, in the save or beside the player",
      op.state == "rolled_back" and all(talk(who) == [tuple(r) for r in by(who)["talk"]] == before[who] for who in ALL), (op.state, talk("h1"), by("h1")["talk"]))
window = int(brief.rules("hire")["talk_window"])
longest = 0
for _ in range(6):
    store.meta.minutes += 30
    moment(lambda: ws.party_banter(ws.banter_crew()))
    longest = max([longest] + [len(talk(who)) for who in ALL])
last = [(row[2].split()[0], row[1]) for row in shown if row[0] == "say"]
check("(two of the three do the talking)", len({who for who, _ in last}) == 2, last)
check("however much they talk, the log keeps its window, the last said in it, for the one who only listened too",
      longest <= window and all(talk(who)[-len(last):] == last for who in ALL), (longest, last, [talk(who) for who in ALL]))

# ---- three of them say six lines at once, more than a turned page keeps
FIVE = [["Player", "Is the ferry running?"], ["Bram", "Not since the flood."], ["Isel", "There's a ford further up."], ["Player", "How deep is it?"], ["Tavi", "Deep enough."]]
stub.exchange = lambda names, first: [{"speaker": n, "text": next(NEW), "gesture": ""} for n in (*names, *names)]
for onto, earlier in (("an empty log", []), ("a log of five lines", FIVE)):
    got, longest = {}, 0
    for who in ALL:                                      # said again for each of them: what one is asked is in the others' logs too
        forget()
        for m in ws.player.party:
            m["talk"] = [list(row) for row in earlier]
        store.save_player(ws.player)
        speakers(3)
        store.meta.minutes += 30
        moment(lambda: ws.party_banter(ws.banter_crew()))
        six = [f"{row[2].split()[0]}: {row[1]}" for row in shown if row[0] == "say"]
        longest = max([longest] + [len(talk(o)) for o in ALL])
        got[who] = six, told(who, "What do you mean by that?")
    check(f"(the three of them say six lines, onto {onto})", all(len(six) == 6 and len({ln.split(':')[0] for ln in six}) == 3 for six, _ in got.values()), got)
    check(f"each of the three, asked about the first of six lines, has it and the five after it, onto {onto}", all(had == six for six, had in got.values()), got)
    check("...and the log keeps its window", longest <= window, longest)
forget()
ws.overheard([(BRAM, f"That makes {n}.") for n in range(1, window + 4)])
check("...were more lines said at once than the window holds, too", [row[1] for row in by("h3")["talk"]] == [f"That makes {n}." for n in range(4, window + 4)], by("h3")["talk"])
ws.overheard([(BRAM, "One more.")])
turned = [f"That makes {n}." for n in range(1, window + 4)][1 - int(brief.rules("hire")["talk_turn"]):] + ["One more."]
check("...and one line more turns a full page to its last few, as in any talk", [row[1] for row in by("h3")["talk"]] == turned, by("h3")["talk"])
game.close()

# ---- a fight: one killed, one lying unconscious, and the last cries out
begin("companions_hear_991_fight", "south_fields", hire(1, BRAM, "fighter", "blunt"), hire(2, ISEL, "priest", "gentle"), hire(3, TAVI, "rogue", "wary"))
forget()
speakers(2)
wolf = ws.world.bestiary["wolf"]
ws.wildlife = (wolf, [combat.fighter_from_creature(wolf, 2, "normal", "e1", name="wolf 1")])
stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e1"}
real = FightService.round


def fatal(self, fight, intent):
    """The round as the dice of this test have it: Tavi killed, Isel down and carried."""
    for who, fate in (("h2", "carried"), ("h3", "dead")):
        fight.get(f"ally_{who}").hp = 0
        by(who)["down_fate"] = fate
    return RoundOutcome(kind="round", notes=[], killed=[(by("h3"), "the wolf")])


quiet_round = lambda self, fight, intent: RoundOutcome(kind="round", notes=[], killed=[])
FightService.round = quiet_round
play("I attack the wolf.", {"kind": "attack", "target": "wolf"})
check("(a fight, all three in it)", ws.combat is not None and all(ws.combat.fight.get(f"ally_h{i}") for i in (1, 2, 3)), ws.combat)
before = {who: talk(who) for who in ALL}
UNASKED["has just been killed in front of them"] = "Tavi! No, get up!"
FightService.round = fatal
play("I strike at the wolf again.")
FightService.round = real
UNASKED.clear()
check("(Bram, the last on his feet, cries out)", said_by(BRAM) == ["Tavi! No, get up!"], shown)
check("a cry in a fight is in the log of the one who gave it", talk("h1") == before["h1"] + [("Bram", "Tavi! No, get up!")], talk("h1"))
check("...and not in the log of one who lies unconscious, or of the dead", talk("h2") == before["h2"] and talk("h3") == before["h3"], (talk("h2"), talk("h3")))
game.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
