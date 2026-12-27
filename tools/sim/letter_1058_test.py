"""(f1058) A letter somebody leaves (docs/design/87_maren_a_mentor.md; npc/letters.py, llm/contracts.py NPCLetter, data/rules/voiced.yaml
letters). The class is anyone written in data who writes to a character: held on a bargeman of the test's own, through the real gateway
and the scene's own voice and checks, then on Maren's table as it ships. By the fault each part catches:
1. a line that is not true is asked for: only those whose `when` holds are, filled, with who writes, to whom and what he knows, after
   letters of nobody's, in one call made outside any transaction;
2. a line is left out: asked for once more, by name, and the second letter stands; the first does when the second asking has no answer;
3. a name nobody gave, a figure, a command, a panel, a word of the game's: sent back; a dash is put right on the way;
4. the name it is to and the writer's are missing, or there twice: each is there once, whatever the letter came with, by no second asking;
5. no call answers, none is allowed, every answer is refused: the lines as they are written, between the two names;
6. a second character's letter holds something of the first's: nothing in it is;
7. a table that cannot be right is played with: the start-up check names a slot nothing fills, a `when` with an unknown word, an empty
   line, a dash, and the rest of its kind, in a person's table and in the sample letters;
8. Maren's: three to six lines whatever happened, in her own voice, and hers alone.
Run: python tools/sim/letter_1058_test.py"""
import copy
import itertools
import re
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 1058)
simlib.install(stub)
simlib.quiet_console()
from engine import budget, data_check, mentor, operation, regard, truth, turnlog                     # noqa: E402
from llm import contracts                                                                            # noqa: E402
from llm.gateway import LLMError                                                                     # noqa: E402
from npc import authored, voiced                                                                     # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


try:
    from npc import letters
except ImportError:
    letters = None
if letters is None or not hasattr(contracts, "NPCLetter") or "letters" not in voiced.V or "letter" not in mentor.M:
    check("a letter is written by one call from what is true (npc/letters.py), under a contract of its own (llm/contracts.py NPCLetter), after "
          "letters of nobody's (voiced.yaml letters), and Maren has what hers may say (mentor.yaml letter)", False,
          (letters is not None, hasattr(contracts, "NPCLetter"), "letters" in voiced.V, "letter" in mentor.M))
    sys.exit(1)

# ---------------------------------------------------------------- a bargeman, his table, and the stand-in that writes for him
OWN = {"id": "own_1058", "name": "Dirk Lobb", "people": "human", "role": "ferryman", "gender": "male", "tier": "significant",
       "epithet": "the man on the barge", "description": "A broad man in a tarred coat.", "personality": "He counts everything over again.",
       "voice": "Plain and slow.", "traits": ["stubborn", "calm"], "concern": "the barge wants a new plank",
       "own": {"who": "{who}, a man, all his life on one barge. Slow, exact, and never in a hurry to be anywhere.", "carries": ["a wet rope"],
               "shapes": ["words_act"], "exchanges": [{"said": "Is it far?", "around": "a landing, a rope", "shape": "words_act",
                                                       "passage": '"Far enough to get wet." Dirk loops the rope once round the post.'}]}}
TABLE = {"know": ["The barge goes down to {port} on the morning water."],
         "lines": [{"text": "The barge has gone, and I have gone with it.", "says": "barge"},
                  {"when": {"paid": True}, "text": "You paid for the rope, and the rope held.", "says": "rope"},
                  {"when": {"paid": False}, "text": "You owe me for a rope.", "says": "owe"},
                  {"when": {"falls": True}, "text": "You went in off the landing {times}, and I had you out {times}.", "says": "landing"},
                  {"when": {"told": {"dog": False}}, "text": "The dog at the lock is called Button.", "says": "button"},
                  {"when": {"answered": "bound"}, "text": "You said that you were bound for {bound}. The road is dry that way.", "says": "road dry"},
                  {"when": {"left": True}, "text": "I have your {left} in the locker.", "says": "{left}"},
                  {"text": "There is a cheese under the crock. It is yours.", "says": "cheese"}]}
SLOTS, WORDS = {"port": {}, "times": {"falls": True}, "bound": {"answered": "bound"}, "left": {"left": True}}, ("paid", "falls", "left", "told", "answered")
_written = authored.written
authored.written = lambda: [*_written(), (OWN, None)]

ASKED, ROWS = [], []
FAIL, DROP = [], set()                                        # the askings that fail, one after another; the tasks the budget drops
LETTERS = []                                                  # what the stand-in writes, one after another, before a letter of its own
real = simlib.below()


def chat(**k):
    title, op = k["format"].get("title"), operation.current()
    ASKED.append(NS(title=title, op=op.kind if op is not None else None, messages=copy.deepcopy(k["messages"]), plain=k.get("plain")))
    if title == "NPCLetter" and FAIL and FAIL.pop(0):
        raise ConnectionError("the model server cannot be reached")
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)
stub.a_NPCLetter = lambda u, k, own=stub.a_NPCLetter: {"letter": LETTERS.pop(0)} if LETTERS else own(u, k)
_allow, _ended = budget.allow, turnlog.voiced


def allow(task, chars):
    if task in DROP:
        raise budget.Dropped(task, "no room this turn (the test's)")
    return _allow(task, chars)


budget.allow, turnlog.voiced = allow, lambda **k: ROWS.append(k)

PLACE = "tilted_plough"
g = simlib.campaign("letter_1058", seed=1058, location=PLACE, minutes=2 * 1440 + 600)
ws, store = g.scene, g.store
ws.enter(PLACE)
simlib.stood_beside(ws, "second")


def writer(block, **names):
    """The person `block` writes, who knows each character by the name given here (none: they never heard it)."""
    npc = authored.make(block, ws.world)
    for who, name in names.items():
        seen = regard.own(npc, ws.acting if who == "first" else who)
        seen.met, seen.knows_as = True, name
    return npc


def sent(npc, letter, *answers, who=None, beside=()):
    """The letter as a scene has it written, in an operation, `answers` being what the stand-in writes, `beside` names that the scene gives:
    what was asked, what came of it."""
    LETTERS[:] = list(answers)
    who = who or ws.acting
    view = truth.scene_of(ws).view(truth.viewer_for_npc(npc, ws.world), "townsfolk")
    voice, checks = ws.voice_of(npc, who, "", [("Stranger", "I said this to the bargeman."), (npc.name, "He said this to me.")]), ws.speech_checks(npc, who, view)
    checks["given_also"] = [*checks["given_also"], *beside]
    a, r, raised = len(ASKED), len(ROWS), []

    def body(op):
        try:
            return letters.write(npc, letter, voice, checks)
        except LLMError as e:
            raised.append(e)
            return letters.as_written(npc, letter, voice)
    op, text = ws.asked_operation("test", "a letter is left", body)
    assert op.state == "committed", op.state
    return NS(text=text, calls=[x for x in ASKED[a:] if x.title == "NPCLetter"], rows=ROWS[r:], raised=bool(raised))


last = lambda x: x.messages[-1]["content"]
whole = lambda x: "\n".join(m["content"] for m in x.messages)
earlier = lambda x: x.messages[1:-1]
told = lambda letter: [t.tell for t in letter.says]

# ---------------------------------------------------------------- 1. what is asked for
dirk = writer(OWN, first="Rook Ashdown", second="Idris Vane")
letter = letters.written(TABLE, {"paid": True, "falls": 3, "answered": {"bound": 1}}, ["dog"], {"port": "Saltreach", "times": "three times", "bound": "the hill farms"})
TRUE = ["The barge has gone, and I have gone with it.", "You paid for the rope, and the rope held.", "You went in off the landing three times, and I had you out three times.",
        "You said that you were bound for the hill farms. The road is dry that way.", "There is a cheese under the crock. It is yours."]
WRITTEN = "Rook Ashdown,\n\n" + "\n\n".join(TRUE) + "\n\nDirk Lobb"
check("1. only the lines that are true are to be said, each filled, in the table's order", told(letter) == TRUE, told(letter))
GOOD = ("Rook,\n\nThe barge has gone down, and I'm on it.\n\nYou paid for the rope. It held, too. You went in off the landing three times, and I had you out by "
        "the collar.\n\nIf it's still the hill farms, the road's dry that way.\n\nThere's a cheese under the crock. Leave the crock.\n\nDirk")
r = sent(dirk, letter, GOOD)
v = r.calls[0]
check("...in one call, as plain text, made outside any transaction", len(r.calls) == 1 and v.plain == "letter" and v.op is None and "npc_letter" not in operation.legacy(),
      [(x.plain, x.op) for x in r.calls])
check("...under the letter's own system text, as it was tried on the real model, and the world's rules as every speaker has them",
      v.messages[0]["content"] == voiced.told(voiced.V["letters"]["system"])
      and v.messages[0]["content"].startswith("You write one letter at a time, as the person who sends it."), v.messages[0]["content"][:200])
check("...who writes is as he is written, by his name, though the character never heard it; then to whom, by the name he knows; what he knows; what it has to say; "
      "and nothing else", last(v) == "WHO: Dirk Lobb, a man, all his life on one barge. Slow, exact, and never in a hurry to be anywhere.\nTO: Rook Ashdown\n"
      "KNOW:\n- The barge goes down to Saltreach on the morning water.\nSAY:\n- " + "\n- ".join(TRUE), last(v))
SAMPLES = voiced.V["letters"]["samples"]
check("...after three letters of nobody's, in the order they stand in, each asked for in the same form", [m["content"] for m in earlier(v)[1::2]] == [s["letter"] for s in SAMPLES]
      and len(SAMPLES) == 3 and all([x.split(":")[0] for x in m["content"].split("\n") if not x.startswith("- ")] == ["WHO", "TO", "KNOW", "SAY"] for m in earlier(v)[::2])
      and [m["content"].split("\n")[:2] for m in earlier(v)[::2]] == [[f"WHO: {s['who']}", f"TO: {s['to']}"] for s in SAMPLES], [m["content"] for m in earlier(v)])
check("...and nothing of a person written in data, nor of what was said between them", not re.search(r"Maren|Holt|Dirk|Lobb|said this", "\n".join(m["content"] for m in earlier(v)))
      and "said this" not in whole(v), whole(v))
check("...what comes is the letter, letter for letter", r.text == GOOD, r.text)
check("...and how it ended is in the turn's row, once however often the operation ran", [(x["npc"], x["words"], x["ended"], x["why"]) for x in r.rows] == [("own_1058", "letter", "first", [])], r.rows)
r = sent(dirk, letter)
check("...the suite's stand-in writes one of every line, for a scene's tests", len(r.calls) == 1 and r.text == WRITTEN, (len(r.calls), r.text))
try:
    letters.written(TABLE, {"paid": True, "falls": 3}, [], {"port": "Saltreach"})
    filled = True
except KeyError:
    filled = False
check("...a line that is true and has a slot with nothing to fill it raises, and is never sent as it stands", not filled)

# ---------------------------------------------------------------- 2. what is left out
HALF = "Rook,\n\nThe barge has gone down, and I'm on it.\n\nYou paid for the rope. It held, too.\n\nThere's a cheese under the crock.\n\nDirk"
r = sent(dirk, letter, HALF, GOOD)
check("2. what is left out is asked for once more by name, and nothing that is there, after the first asking and its letter", len(r.calls) == 2
      and TRUE[2] in last(r.calls[1]) and TRUE[3] in last(r.calls[1]) and not any(x in last(r.calls[1]) for x in (TRUE[0], TRUE[1], TRUE[4]))
      and [m["content"] for m in r.calls[1].messages[-3:-1]] == [last(r.calls[0]), HALF], last(r.calls[-1]))
check("...the second is what comes, and the turn's row says what the first left out", r.text == GOOD and [x["ended"] for x in r.rows] == ["second"] and TRUE[2] in " ".join(r.rows[0]["why"]), (r.text, r.rows))
r = sent(dirk, letter, HALF, HALF.replace("on it", "aboard"), GOOD)
check("...left out again, the second stands as it is: it is asked for once more, never twice", len(r.calls) == 2 and r.text == HALF.replace("on it", "aboard"), (len(r.calls), r.text))
r = sent(dirk, letter, GOOD.replace("If it's still the hill farms, the road's dry that way.\n\n", ""), GOOD.replace("gone down,", "gone down to Saltreach,"))
check("...the second may say all that the first was given, the name and the figure that its own asking does not hold", len(r.calls) == 2
      and not re.search("Saltreach|three", last(r.calls[1])) and "to Saltreach," in r.text and "three times" in r.text, (last(r.calls[-1]), r.text))
FAIL.extend([False, True, True])
r = sent(dirk, letter, HALF, GOOD)
FAIL.clear()
check("...a second asking that has no answer leaves the first", r.text == HALF and not r.raised and [x["ended"] for x in r.rows] == ["first"], (r.text, r.rows))
r = sent(dirk, letter, GOOD.replace("road's", "ROAD'S").replace("a cheese", "the cheeses' king, a cheese"))
check("...a line is there by any one of its words, in any case and with whatever hangs on it", len(r.calls) == 1, [last(x) for x in r.calls[1:]])
forgot = letters.written(TABLE, {"left": True}, ["dog"], {"port": "Saltreach", "left": "lantern"})
LEFT = "Rook,\n\nThe barge has gone. The cheese is yours.{}\n\nDirk"
asked = [len(sent(dirk, forgot, LEFT.format(x), LEFT.format(x)).calls) for x in ("", " Your lantern's in the locker.")]
check("...and those words may be what a slot was filled with", told(forgot)[1] == "I have your lantern in the locker." and asked == [2, 1], (told(forgot), asked))

# ---------------------------------------------------------------- 3. what is sent back
for what, wrong, word in (("a name that nobody gave", "I had you out with Tobias Crane.", "Tobias Crane"), ("a name out of a sample letter", "I had you out with Idony Brill.", "Idony Brill"),
                          ("a figure that nobody gave", "I had you out in under 40 breaths.", "40"),
                          ("an amount that nobody gave", "I had you out by five fingers.", "five"), ("a command", "I had you out. Try #swim.", "#swim"),
                          ("a panel", "I had you out. It's in your pack panel.", "panel"), ("a word of the game's", "I'd have had any player out.", "player")):
    r = sent(dirk, letter, GOOD.replace("the collar.", f"the collar. {wrong}"), GOOD)
    check(f"3. {what} is sent back, saying which", len(r.calls) == 2 and word in last(r.calls[1]) and "rejected" in last(r.calls[1]) and r.text == GOOD, (last(r.calls[-1]), r.text))
r = sent(dirk, letter, GOOD.replace("three times", "3 times"))
check("...one that was given is not, whichever way it is written", len(r.calls) == 1 and "3 times" in r.text, [last(x) for x in r.calls[1:]])
r = sent(dirk, letter, GOOD.replace("the collar.", "the collar. Ask Osric Thane."), beside=["lock keeper: Osric Thane"])
check("...nor is a name that the scene gives beside, which anyone here may say", len(r.calls) == 1 and "Osric Thane" in r.text, [last(x) for x in r.calls[1:]])
r = sent(dirk, letter, GOOD.replace("The barge has gone down", "Somebody ought to have told you. The barge has gone down").replace("Rook,\n\n", "Rook,\n"))
check("...nor is the word that opens the letter, after the name it is to, taken for somebody's name", len(r.calls) == 1 and r.text.startswith("Rook,\n\nSomebody ought"), [last(x) for x in r.calls[1:]])
r = sent(dirk, letter, GOOD.replace("gone down, and", f"gone down {chr(0x2014)} and"))
check("...a dash is put right, with no second asking", len(r.calls) == 1 and r.text == GOOD, r.text)

# ---------------------------------------------------------------- 4. the two names
LITTLE = letters.written({"know": ["The barge runs on the morning water."], "lines": [TABLE["lines"][0]]}, {}, (), {})
BODY = "The barge has gone down.\n\nMind the landing."
for what, raw, to, by in (("both are there", "Rook,\n\n{}\n\nDirk", "Rook", "Dirk"), ("neither is", "{}", "Rook Ashdown", "Dirk Lobb"),
                          ("none stands before it", "{}\n\nDirk Lobb", "Rook Ashdown", "Dirk Lobb"), ("none stands after it", "Rook Ashdown,\n\n{}", "Rook Ashdown", "Dirk Lobb"),
                          ("the letter runs on from the one and into the other", f"Rook, t{BODY[1:]} Dirk", "Rook", "Dirk"),
                          ("they stand on lines of their own with none left free", "Rook,\n{}\nDirk.", "Rook", "Dirk"),
                          ("there is a greeting, and a farewell", "Dear Rook,\n\n{}\n\nYours,\n\nDirk Lobb", "Rook", "Dirk Lobb"),
                          ("neither is a name", "To the one who fell in,\n\n{}\n\nThe man on the barge", "Rook Ashdown", "Dirk Lobb"),
                          ("the last is somebody else's", "Rook,\n\n{}\n\n" + SAMPLES[2]["letter"].split("\n")[-1], "Rook", "Dirk Lobb"),
                          ("a dash hangs on the last", "Rook,\n\n{}\n\n" + chr(0x2014) + " Dirk", "Rook", "Dirk")):
    r = sent(dirk, LITTLE, raw.format(BODY))
    check(f"4. when {what}, each is there once, and it was not asked for again", len(r.calls) == 1 and r.text == f"{to},\n\n{BODY}\n\n{by}", (len(r.calls), r.text))
r = sent(dirk, LITTLE, f"Rook,\n\n{BODY}\n\nYours, Dirk\n\nP.S. Leave the crock.")
check("...a postscript goes before his name", len(r.calls) == 1 and r.text == f"Rook,\n\n{BODY}\n\nP.S. Leave the crock.\n\nDirk Lobb", r.text)
r = sent(dirk, LITTLE, "The barge has gone down, Rook, and they still call me Dirk.")
check("...a name inside the letter is left where it is", r.text == "Rook,\n\nThe barge has gone down, Rook, and they still call me Dirk.\n\nDirk", r.text)
r = sent(writer(OWN, first="St. John Ashe"), LITTLE, f"St. John Ashe,\n\n{BODY}\n\nDirk")
check("...a full stop in a name ends no sentence", r.text == f"St. John Ashe,\n\n{BODY}\n\nDirk", r.text)
r = sent(writer(OWN, first=""), LITTLE, BODY)
unnamed = r.text.split(",\n")[0]
check("...one whose name he never heard is written to all the same, by a word of the table's", unnamed.lower() == voiced.V["letters"]["nameless"] and unnamed[:1].isupper()
      and f"\nTO: {unnamed}\n" in last(r.calls[0]) and r.text == f"{unnamed},\n\n{BODY}\n\nDirk Lobb", r.text)

# ---------------------------------------------------------------- 5. no letter comes
STRANGER = GOOD.replace("the collar.", "the collar, as Tobias Crane saw.")
for how, arm, answers in (("no call answers", lambda on: FAIL.extend([True, True]) if on else FAIL.clear(), ()),
                          ("the budget drops it", lambda on: DROP.add("npc_letter") if on else DROP.clear(), ()),
                          ("every answer is refused", lambda on: None, (STRANGER, STRANGER.replace("Crane", "Drane")))):
    arm(True)
    r = sent(dirk, letter, *answers)
    arm(False)
    check(f"5. {how}: whoever asked is told so, and the lines stand as they are written, between the two names", r.raised and r.text == WRITTEN, (r.raised, r.text))
    check("...and the turn's row says so", [x["ended"] for x in r.rows] == ["written"] and "no answer" in str(r.rows[0]["why"]), r.rows)

# ---------------------------------------------------------------- 6. two characters
other = letters.written(TABLE, {"paid": False, "falls": 0, "answered": {}}, [], {"port": "Saltreach"})
OTHERS = [TRUE[0], "You owe me for a rope.", "The dog at the lock is called Button.", TRUE[4]]
r = sent(dirk, other, "Idris,\n\nThe barge has gone, and me with it. You owe me for a rope.\n\nThe dog's called Button. The cheese is yours.\n\nDirk", who="second")
v = r.calls[0]
check("6. a second character's letter is to them, of what is true of them", "\nTO: Idris Vane\n" in last(v) and last(v).endswith("SAY:\n- " + "\n- ".join(OTHERS)) and r.text.startswith("Idris,\n\n"), last(v))
check("...and holds nothing of the first's: no name, no line, no figure, no answer of theirs", not re.search(r"Rook|Ashdown|held|landing|three|hill farms", whole(v) + r.text), whole(v))
FAIL.extend([True, True])
r = sent(dirk, other, who="second")
FAIL.clear()
check("...nor does it as it is written", r.text == "Idris Vane,\n\n" + "\n\n".join(OTHERS) + "\n\nDirk Lobb", r.text)

# ---------------------------------------------------------------- 7. the tables, as the game starts
check("7. a sound table passes", letters.table_problems(TABLE, SLOTS, WORDS) == [], letters.table_problems(TABLE, SLOTS, WORDS))
DASH = chr(0x2014)
line = lambda n, **change: (lambda t: t["lines"][n - 1].update(change))
for what, change, *words in (("a slot nothing fills", line(1, text="The barge has gone to {harbour}."), "lines 1", "{harbour}"),
                             ("a slot that its `when` does not make sure of", line(3, text="You owe me for a rope, {times}."), "lines 3", "{times}"),
                             ("a slot nothing fills in what he knows", lambda t: t.update(know=["The barge goes down to {harbour}."]), "know", "{harbour}"),
                             ("...or one that is not always filled", lambda t: t.update(know=["You went in {times}."]), "know", "{times}"),
                             ("a `when` with an unknown word", line(2, when={"payed": True}), "lines 2", "payed"),
                             ("an empty line", line(5, text="  "), "lines 5", "text"),
                             ("a line that has none", lambda t: t["lines"][4].pop("text"), "lines 5", "text"),
                             ("no word to know a line by", line(8, says=""), "lines 8", "says"),
                             ("words to know a line by that are not its own", line(8, says="chease"), "lines 8", "says"),
                             ("a dash in a line", line(1, text=f"The barge has gone {DASH} and I have gone with it."), "lines 1", "dash"),
                             ("a dash in what he knows", lambda t: t.update(know=["The barge goes down - on the morning water."]), "know", "dash"),
                             ("nothing that he knows", lambda t: t.update(know=[]), "know"),
                             ("no line that is always true", lambda t: t.update(lines=t["lines"][1:7]), "always"),
                             ("no lines", lambda t: t.update(lines=[]), "always")):
    table = copy.deepcopy(TABLE)
    change(table)
    got = letters.table_problems(table, SLOTS, WORDS)
    check(f"...refused, and it says where: {what}", got and all(any(w in x for x in got) for w in words), got)
hers = lambda change: data_check.letter_problems({**mentor.M, "letter": change(copy.deepcopy(mentor.M["letter"]))})
check("...Maren's is held to what engine/mentor.py gives it, as the game starts", data_check.letter_problems() == []
      and any("mentor.yaml letter" in x and "{weapon}" in x for x in hers(lambda t: {**t, "lines": [{"text": "The {weapon} is yours.", "says": "yours"}]}))
      and any("mentor.yaml letter" in x and "event" in x for x in hers(lambda t: {**t, "lines": [*t["lines"], {"when": {"event": "hall"}, "text": "I saw you.", "says": "saw"}]})), data_check.letter_problems())
check("...and one of no shape is one thing wrong, never a crash", len(hers(lambda t: None)) == 1 and len(hers(lambda t: [])) == 1 and len(hers(lambda t: {**t, "lines": ["a line"]})) == 1,
      (hers(lambda t: None), hers(lambda t: []), hers(lambda t: {**t, "lines": ["a line"]})))


def section(change):
    """What the check says of the sample letters and the sentences with something of them changed."""
    D = copy.deepcopy(voiced.V)
    change(D["letters"])
    return voiced.problems(D)


sample = lambda **change: (lambda t: t["samples"][1].update(change))
check("...the letters of nobody's pass, and the sentences beside them", section(lambda t: None) == [], section(lambda t: None))
for what, change, *words in (("a second asking that does not name what was left out", lambda t: t.update(left_out="Write it again."), "left_out", "{left}"),
                             ("a reason that does not name the word", lambda t: t["refused"].update(figure="No."), "figure", "{word}"),
                             ("no system text", lambda t: t.update(system=" "), "system"),
                             ("no word for one whose name is not known", lambda t: t.pop("nameless"), "nameless"),
                             ("no words of the game's", lambda t: t.update(game=[]), "game"),
                             ("no sample", lambda t: t.update(samples=[]), "samples"),
                             ("a sample nobody writes", sample(who=""), "samples 2", "who"),
                             ("a sample with nothing to say", sample(say=[]), "samples 2", "say"),
                             ("a sample that does what a letter is sent back for", sample(letter="To whoever,\n\nI fell on it 40 times.\n\nHobb"), "samples 2", "40"),
                             ("a dash", sample(letter=f"To whoever,\n\nI fell on it {DASH} hard."), "samples 2", "dash")):
    got = section(change)
    check(f"...refused in the rules: {what}", got and all(any(w in x for x in got) for w in words), got)

# ---------------------------------------------------------------- 8. Maren's
T, HER = mentor.M["letter"], next(b for b, _ in _written() if b["id"] == mentor.M["npc"]["id"])
maren = writer(HER, first="Rook")
counts, wrong = set(), []
for gave, downs, said, answered in itertools.product((True, False), (0, 2), ([], ["fire"]), ({}, {"brother": 3}, {"brother": 2, "buy": 0}, {"brother": 3, "buy": 3})):
    it = letters.written(T, {"gave_draught": gave, "downs": downs, "answered": answered}, said, {"times": "twice", "buy": "boots that don't leak"})
    counts.add(len(it.says))
    text = "\n\n".join(told(it))
    wrong += letters.left_out(it.says, text)
    said_so = [("got the draught into me" in text) == gave, ("You went down twice" in text) == (not gave and downs > 0), ("you did not need me" in text) == (not gave and not downs),
               ("Ansa" in text) == (not said), ("My brother wants" in text) == (answered.get("brother") == 3), ("boots that don't leak" in text) == ("buy" in answered)]
    wrong += [] if all(said_so) and "No cart" in text and "for drinking" in text else [(gave, downs, said, answered, text)]
check("8. whatever happened, hers says three to six things, each true of it, and each to be known by a word of its own", counts == {3, 4, 5, 6} and wrong == [], (counts, wrong[:2]))
letter = letters.written(T, {"gave_draught": True, "downs": 1, "answered": {"brother": 4}}, ["fire"], {"times": "once"})
HERS = ("Rook,\n\nNo cart was ever going to bring Dov and Linnet. I've gone up the road to look for them.\n\nI had both hands full of troll, and you got the draught into me. "
        "I've thought about that.\n\nI told my brother. He didn't believe it.\n\nThe draught's yours. It's for drinking.\n\nMaren")
r = sent(maren, letter, HERS)
v = r.calls[0]
check("...she writes as she is written, by her name, with what she knows of the late party and of the hunt", last(v).startswith("WHO: Maren Holt, an adventurer of the A rank, out of the capital.")
      and "{" not in last(v) and "\nTO: Rook\nKNOW:\n- Dov and Linnet, my own party," in last(v) and "three wolves" in last(v), last(v))
check("...no sample is hers, nor names anyone of hers or of the game's", not re.search(r"Maren|Holt|Dov|Linnet|Ansa|Wilf|Parth|Greywood|guild", str(earlier(v))), earlier(v))
check("...and what comes is the letter", len(r.calls) == 1 and r.text == HERS, (r.text, [last(x) for x in r.calls[1:]]))

found = data_check.check()
check("the game's own tables pass, all of them", found == [], found)
_hers, data_check.letter_problems = data_check.letter_problems, lambda *a: ["mentor.yaml letter: planted"]
check("...and the check of her letter is one of those the game starts with", data_check.check() == ["mentor.yaml letter: planted"], data_check.check())
data_check.letter_problems = _hers
authored.written, budget.allow, turnlog.voiced = _written, _allow, _ended
g.close()
SPY()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
