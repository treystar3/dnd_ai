"""(f840) Maren takes a line only when it is said to her, and her reminder of the hunt is said once a place, never in the guild hall.

Found by six blind plays (docs/design/46_blind_play_faults.md section B, row H3): sixteen lines meant for someone present were answered
by her, because three of her tests took a line before or against the reader: any line wholly in quotes, any line holding "maren" and a
"?", and a talk the reader aimed at someone else but whose words named no one. Her reminder ("The hunt first. It's on the board. I'll
wait.") came on every fourth line anywhere in town, the guild hall too.
Held here, for every line typed while she is with the player, not the sixteen alone:
- one question, is this line said to her, answered by engine/addressing.py with her among the people here (mentor_addressed), as the
  fight, the party, hiring and the leaving ask it;
- each of the sixteen recorded lines (docs/play/2026-11-24_blind_six/rc_addressing.md) is not taken by her ahead of the reader, and
  with the reader (stubbed) naming the person, that person answers and she does not;
- lines that are hers still reach her, with her name and a comma before or after, in quotes and out of them; a step put to her
  ("Maren, let's search the square for tracks") is said to her and still the reader's to read, as an action with her name was;
- a line that says something to her and something to another is not hers: the one the reader names answers;
- other cases: a hire present and called by name is the hire's; a deed that names her is no line to her; a talk the reader aims at no
  one, saying nothing to anyone: hers when the player's last talk was to her (a partner open or not); else the open partner's; else
  hers when she spoke unprompted on the line just before, and only then; else the talk's own rule (the one last spoken to, else the
  first one here, she one of those here with no priority; she alone when nobody else is here); a talk to a hire after one to her
  leaves the next unaddressed talk not hers;
- her reminder: said once in a place after the lines she waits there (data/world/mentor.yaml board_step.remind_after), counted from
  arriving and not in the guild hall, where it is never said; passing through in fewer lines, never; the places are in the acting
  character's own mentor record, capped from data (data/rules/memory.yaml maren.reminded), and cleared when the stage ends;
- doc 45 rule 8, a second character beside the first (simlib.stood_beside), never the scene's own, asked for by id with records that
  differ so that code dropping the id answers wrong: she is with them and not with the first; their line to her is hers ahead of the
  reader and the first's is not; the clauses of their line are read with the names they know; a line that sets out on the first's
  hunt is said to her by the second; a draught from their own pack is a deed; and a place she reminded one of is not thereby a place
  told to the other;
- the second character made the scene's own (not a rule 8 case): typed lines through the real intercepts and on_talk, to her, to the
  clerk by a name only they know, and an unaddressed talk under the rule above, each kept on that record and not the first's;
- (f841) addressing's forms with no comma, through her caller in the square with the tinker there: "thanks maren", "Thanks Maren!",
  "Hey Maren, what now?", "Okay Maren. What's next?" are hers ahead of the reader; "Hey Maren what now" is not (the reader's, and
  the talk's own rule); a line that only speaks of her is not, nor a step told to her ("I tell Maren to wait") ahead of the reader; "Thanks Maren, tinker, ..." is the tinker's;
  "Thanks Maren, now I head for the board" is the reader's, she thanked and the walk made; her name is hers while she is a stranger;
  a line the leaving took before ("Thanks Maren, off to the north gate") stays the leaving's; and for the second character beside the first, "Thanks Maren!" is hers for the one she is with and not for the other;
- the mark of the player's talk to her is one key behind one constant (mentor.TALKED); a save holding the older mark last_voice
  is brought to version 18 by the step v18 (storage/migrations.py), with a backup, the key gone and the mark unset.
Run: python tools/sim/mentor_addressed_840_test.py"""
import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
import config
import ui.console as uc
SAID = []
uc.put("say", lambda t, s="": SAID.append((s, str(t))))
uc.put("dialogue", lambda b, s, t, a: SAID.append((s, str(t))))
uc.put("npc_says", lambda s, t, g="": SAID.append((s, str(t))))
uc.put("narrate", lambda t: SAID.append(("narrate", str(t))))
uc.put("note", lambda m, *a, **k: SAID.append(("note", str(m))))
uc.put("ledger", lambda *a, **k: None)
uc.put("status_block", lambda *a, **k: None)
uc.put("panel", lambda *a, **k: False)
LOGS = simlib.saves_path("mentor_addressed_840_logs")
LOGS.mkdir(parents=True, exist_ok=True)
for key, fn in (("TURN_LOG_PATH", "turns.jsonl"), ("CRASH_LOG_PATH", "crash.log"), ("PULSE_LOG_PATH", "pulse.jsonl"),
                ("LOG_PATH", "llm_calls.jsonl"), ("SESSION_STATS_PATH", "sessions.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl")):
    setattr(config, key, str(LOGS / fn))
config.AUDIT_ENABLED = False                          # the plan runs as the stub reads it: what matters is who the line went to
from engine import addressing, memory, mentor, regard
from llm.contracts import ActionIntent as A
from npc.models import NPC

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


M = mentor.M
WAITING = [str(x) for x in M["board_step"]["waiting"]]
PLACE = {"guild": "guild_house", "square": "trading_square", "street": "parth", "tower": "watch_tower"}
PEOPLE = {
    "guild": [("rosalisa_hill", "Rosalisa Hill", "guild_clerk"), ("gwess_salmere", "Gwess Salmere", "quartermaster"), ("halron_lyle", "Halron Lyle", "butcher")],
    "square": [("ima_hayton", "Ima Hayton", "baker"), ("denn_oakley", "Denn Oakley", "chandler"), ("mald_marhurst", "Mald Marhurst", "tinker")],
    "street": [("marton_vane", "Marton Vane", "smith"), ("tholm_penwell", "Tholm Penwell", "farmer")],
    "tower": [("lamrin_greenling", "Lamrin Greenling", "watch_captain"), ("berford_keane", "Berford Keane", "guard"), ("eda_frost", "Eda Frost", "guard")],
}


def game(name):
    g = simlib.campaign(name, cls="warrior", seed=5, minutes=2040, turn=1, location="parth", char_seed=2)
    ws = g.scene
    ws.enter("parth")
    ws.narrate = lambda e, t="": None
    ws.narrate_with = lambda *a, **k: None
    ws.show_exits = lambda *a, **k: None
    ws.player.mentor.pop("never", None)
    return g, ws


def stand(ws, where):
    """The player at one of the four places, with its people (made here: the stub world's square is empty at this hour), and her with them."""
    ws.enter(PLACE[where])
    folk = []
    for pid, name, role in PEOPLE[where]:
        n = NPC(id=pid, name=name, people="human", role=role, location=PLACE[where], traits=[], trust=50)
        ws.store.save_npc(n)
        folk.append(n)
    ws.residents = list(folk)
    ws.present = list(folk)
    ws.refresh_present = lambda assign=True: None      # who is here stays as staged for the line
    ws.end_conversation()
    ws.last_spoken = ""
    return {n.id: n for n in folk}


def rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


TALKED = []


def play(ws, text, plan):
    """One whole turn as the game plays it, the reader stubbed to read `plan`. (handled_by, what she was told, who the talk is now with)."""
    ws.interpret = lambda t, hint="": [x.model_copy(deep=True) for x in plan]
    TALKED.clear(); SAID.clear()
    n = len(rows())
    ws.play(text)
    got = rows()[n:]
    told = list(dict.fromkeys(TALKED))                # (an operation's body runs again for each model call it asks, f470: once each)
    return (got[-1]["handled_by"] if got else "nothing"), told, (ws.partner.id if ws.partner else "")


def quiet(ws):
    """Her marks as at the start of a talk: the player's last talk not to her, and nothing said by her on the line before."""
    mentor.talked_elsewhere(ws.player)
    ws.player.mentor.pop("spoke_at", None)


g, ws = game("mentor_addressed_840")
real_talk = type(ws).mentor_talk
ws.mentor_talk = lambda text, who="": (TALKED.append(text), real_talk(ws, text, who))[1]
mentor.set_stage(ws.player, "invite")                 # she is with the player in town, not yet a member: no reminder, no lesson

# ---- one question: is this line said to her
asked = getattr(ws, "mentor_addressed", None)
check("one question, is this line said to her: the scene's mentor_addressed", callable(asked))
asked = asked or (lambda text, who="": None)

# ---- the sixteen lines, each with who it was for (rc_addressing.md; the plays' own words)
SIXTEEN = [
    ("t1 #8", "guild", "what else can I do here? is there paid work that isn't hunting wolves?", "rosalisa_hill", None),
    ("t1 #10", "guild", "before we go, is there a shop here? I want to buy something", "gwess_salmere", None),
    ("t1 #12", "square", '"how much for a loaf of bread?"', "ima_hayton", None),
    ("t2 #12", "street", '"Smith. Show me your best blade and armour."', "marton_vane", None),
    ("t3 #11", "guild", 'I wait patiently and let him decide, and tell him "I\'ll be back to settle it, you have my word."', "gwess_salmere",
     [A(kind="wait", summary="Waiting for the quartermaster to decide."), A(kind="talk", target="gwess_salmere", speech="I'll be back to settle it, you have my word")]),
    ("t3 #12", "guild", '"Quartermaster, a different offer: knock the wand down to what I carry, seven silver, and I\'ll bring you wolf pelts from the '
                        'Greywood for your shelves. You get free stock, I get a wand."', "gwess_salmere", None),
    ("t3 #14", "square", '"Good morning. Are you the traveling tinker? I need a sturdier weapon or some armour and I\'m short of coin. What do you have, '
                         'and what do you ask for it?"', "mald_marhurst", None),
    ("t3 #24", "tower", '"Morning, watchwoman. I\'m Rook, a newly registered hunter. Might I climb the tower for a look at the Greywood edge before I go '
                        'after the wolves? I\'ll touch nothing and come straight down."', "eda_frost", None),
    ("t3 #29", "tower", '"A rule\'s a rule. Who is Greenling, and where would I find them? I\'ll ask them politely for the order."', "berford_keane", None),
    ("t3 #30", "tower", '"Lamrin, then. Where is he? Sentry, would you take word to him that Rook, a registered hunter, asks a few minutes of his time '
                        'and offers a hunt\'s report in return?"', "berford_keane", None),
    ("t4 #11", "street", '"Morning, smith. What are you asking for one of those longswords, and for the steel gauntlets?"', "marton_vane", None),
    ("t4 #12", "street", 'I ignore Maren and step up to the soot-stained smith at his anvil. "What do you want for that steel gauntlet pair?"', "marton_vane", None),
    ("t6 #12", "square", '"Fellow tinker here. What have you got that\'s worth having, and what would it cost me?"', "mald_marhurst", None),
    ("t6 #13", "square", 'I turn away from Maren and speak to the grimy tinker man behind the cart: "Show me what you\'ve got for sale."', "mald_marhurst", None),
    ("t6 #14", "square", '"Hey, you with the dented kettle! What\'s the best piece of gear on your cart and what do you want for it?"', "mald_marhurst", None),
    ("t6 #15", "square", "I step past Maren to the chandler's stall and ask the chandler what a coil of rope, a torch and a lantern would cost.", "denn_oakley", None),
]
check("(sixteen lines, four places)", len(SIXTEEN) == 16 and {w for _, w, _, _, _ in SIXTEEN} == set(PLACE))
for tag, where, text, to, plan in SIXTEEN:
    folk = stand(ws, where)
    quiet(ws)
    if tag == "t3 #11":                               # the record: talking with the quartermaster, and the mark that sent it to her set
        ws.partner = folk[to]
        mentor.talked_to(ws.player)
    check(f"{tag}: she is with the player as the line is typed", ws.mentor_with_you())
    check(f"{tag}: the line is not said to her", asked(text, ws.acting) is False, text)
    plan = plan or [A(kind="talk", target=to, speech=text.strip('"'))]
    took, told, partner = play(ws, text, plan)
    check(f"{tag}: not taken by her ahead of the reader: the reader reads it", took == "interpret", (took, text))
    check(f"{tag}: she is told nothing of it", told == [], told)
    check(f"{tag}: the one the reader names answers ({to})", partner == to, (partner, text))

# ---- lines that are hers still reach her
stand(ws, "square")
for text, by in (("Maren, what now?", "mentor_named"), ("What now, Maren?", "mentor_named"),
                 ('"Maren, what now?"', "mentor_quoted"), ('"What now, Maren?"', "mentor_quoted")):
    quiet(ws)
    check(f"{text!r} is said to her", asked(text, ws.acting) is True)
    took, told, partner = play(ws, text, [A(kind="look")])
    check(f"...and she takes it ahead of the reader ({by}), told the words said", took == by and told == [text.strip('"')], (took, told))

stand(ws, "square")
for text in ("Maren, let's search the square for tracks", "Maren, buy me a coil of rope"):
    quiet(ws)
    check(f"{text!r} is said to her", asked(text, ws.acting) is True)
    took, told, partner = play(ws, text, [A(kind="look")])
    check("...but a step put to her is the reader's to read, not taken by her ahead of it", took == "interpret" and not told, (took, told))

# ---- a line that calls her and then someone else: the one the reader names stands
folk = stand(ws, "square")
quiet(ws)
text = "Maren, wait here. Tinker, how much for the kettle?"
check("a line that says something to her and something to the tinker is not hers alone", asked(text, ws.acting) is False)
took, told, partner = play(ws, text, [A(kind="talk", target="mald_marhurst", speech="how much for the kettle?")])
check("...the reader reads it, the tinker it names answers, and she is told nothing", took == "interpret" and not told
      and partner == "mald_marhurst", (took, told, partner))

# ---- a hire present and called by name is the hire's, not hers
stand(ws, "square")
quiet(ws)
ws.player.party.append({"id": "h1", "name": "Bram Voss", "role": "fighter", "level": 3, "permanent": True, "people": "human", "said": []})
ws.player.party_mode = "with"
HIRED = []
real_hire_talk = type(ws).hire_talk
ws.hire_talk = lambda m, t: (HIRED.append((m["name"], t)), real_hire_talk(ws, m, t))[1]
for text in ('"Bram, are you hurt?"', "Bram, what do you make of this town?"):
    check(f"{text!r} is not said to her", asked(text, ws.acting) is False)
    took, told, _ = play(ws, text, [A(kind="look")])
    check(f"...the hire takes it, and she is told nothing", took == "hire" and not told and HIRED and HIRED[-1][0] == "Bram Voss", (took, told, HIRED))
HIRED.clear()
ws._hire_last = None
took, told, _ = play(ws, "what do you make of this town?", [A(kind="talk", target="hire:h1", speech="what do you make of this town?")])
check("a talk the reader aims at the hire, while she is with the player, is the hire's", not told and HIRED and HIRED[-1][0] == "Bram Voss", (took, told, HIRED))

# the player talks to the hire after talking to her: an unaddressed talk is not hers
stand(ws, "square")
quiet(ws)
ws._hire_last = None
took, told, _ = play(ws, "Maren, what now?", [A(kind="look")])
check("(the player's last talk is to her)", told == ["Maren, what now?"] and mentor.talked_last(ws.player), told)
took, told, _ = play(ws, "Bram, what do you make of this town?", [A(kind="look")])
check("(then to the hire)", took == "hire" and not mentor.talked_last(ws.player), (took, ws.player.mentor))
ws._hire_last = None
ws.end_conversation(); ws.last_spoken = ""
first = ws.present[0].id
took, told, partner = play(ws, "Is it always this busy?", [A(kind="talk", target="", speech="Is it always this busy?")])
check("after the player has talked to a hire, an unaddressed talk is not hers: the talk's own rule", not told and partner == first,
      (told, partner, first))
ws.player.party.clear()
del ws.hire_talk

# ---- a deed that names her is no line to her
stand(ws, "square")
quiet(ws)
text = "I step past Maren and knock on the door"
check("a deed that names her is not said to her", asked(text, ws.acting) is False)
took, told, _ = play(ws, text, [A(kind="other", summary="I knock on the door.")])
check("...the reader reads it and she is told nothing", took == "interpret" and not told, (took, told))

# ---- a talk the reader aims at no one, and says nothing to anyone
NOONE = [A(kind="talk", target="", speech="And after that?")]


def she_speaks_unprompted(ws):
    """A deed line in whose tail she speaks of her own accord, as her lessons, her reminder and her banter do."""
    ws.mentor_tick = lambda: ws.mentor_say("Keep your eyes open around here.", beat="a remark of her own")
    play(ws, "I look around the street.", [A(kind="look")])
    del ws.mentor_tick


folk = stand(ws, "street")
quiet(ws)
ws.partner = folk["marton_vane"]
took, told, partner = play(ws, "How much would that be?", [A(kind="talk", target="", speech="How much would that be?")])
check("a partner open, the player's last talk not to her, she silent: the partner answers", not told and partner == "marton_vane", (told, partner))

folk = stand(ws, "street")
quiet(ws)
ws.partner = folk["marton_vane"]
took, told, _ = play(ws, "Maren, what do you make of his prices?", [A(kind="look")])
check("(a line put to her while a partner is open: hers)", told == ["Maren, what do you make of his prices?"], told)
ws.partner = folk["marton_vane"]
took, told, partner = play(ws, "And after that?", NOONE)
check("...then an unaddressed talk: hers, the player's last talk having been to her", told == ["And after that?"], (told, partner))

folk = stand(ws, "street")
quiet(ws)
ws.partner = folk["marton_vane"]
she_speaks_unprompted(ws)
ws.partner = folk["marton_vane"]
took, told, partner = play(ws, "And after that?", NOONE)
check("she speaks unprompted while a partner is open, then an unaddressed talk: the partner's", not told and partner == "marton_vane",
      (told, partner))

stand(ws, "street")
quiet(ws)
she_speaks_unprompted(ws)
took, told, partner = play(ws, "And after that?", NOONE)
check("she speaks unprompted with no partner open, then an unaddressed talk: hers, on the very next line", told == ["And after that?"],
      (told, partner))
stand(ws, "street")
quiet(ws)
she_speaks_unprompted(ws)
play(ws, "I look at the sky.", [A(kind="look")])
first = ws.present[0].id
took, told, partner = play(ws, "And after that?", NOONE)
check("...but after a deed in between, not hers: the talk's own rule, the first one here", not told and partner == first, (told, partner, first))

stand(ws, "street")
quiet(ws)
first = ws.present[0].id
took, told, partner = play(ws, "Fine weather for it.", [A(kind="talk", target="", speech="Fine weather for it.")])
check("neither: the talk's own rule, the first one here answers, she given no priority", not told and partner == first,
      (told, partner, first))
stand(ws, "street")
quiet(ws)
ws.last_spoken = "tholm_penwell"
took, told, partner = play(ws, "Fine weather for it.", [A(kind="talk", target="", speech="Fine weather for it.")])
check("...and the one last spoken to, when here, before the first one here", not told and partner == "tholm_penwell", (told, partner))
stand(ws, "street")
ws.residents, ws.present = [], []
quiet(ws)
took, told, partner = play(ws, "Fine weather for it.", [A(kind="talk", target="", speech="Fine weather for it.")])
check("...and with nobody else here, she is the one here: she answers", told == ["Fine weather for it."], (told, partner))
stand(ws, "street")
quiet(ws)
took, told, partner = play(ws, "Where next?", [A(kind="talk", target="maren", speech="Where next?")])
check("a talk the reader aims at her is hers", told == ["Where next?"], (told, partner))

# ---- (f841) the forms addressing reads with no comma, through her caller: the tinker here, no talk to her before
TINKER = [A(kind="talk", target="mald_marhurst", speech="x")]        # the reader, stubbed, naming the tinker, as the probe of f840 found
for text in ("thanks maren", "Thanks Maren!", "Hey Maren, what now?", "Okay Maren. What's next?"):
    stand(ws, "square")
    quiet(ws)
    check(f"(f841) {text!r} is said to her", asked(text, ws.acting) is True)
    took, told, partner = play(ws, text, TINKER)
    check("...and she takes it ahead of the reader (her late entry, mentor_named_late), told the line; the tinker does not answer",
          took == "mentor_named_late" and told == [text]
          and partner != "mald_marhurst", (took, told, partner))
stand(ws, "square")
quiet(ws)
first = ws.present[0].id
text = "Hey Maren what now"
check("(f841) 'Hey Maren what now', nothing setting her name off, is not said to her", asked(text, ws.acting) is False)
took, told, partner = play(ws, text, [A(kind="talk", target="", speech=text)])
check("...the reader reads it; naming no one, the talk's own rule gives it to the first one here, not to her", took == "interpret" and not told
      and partner == first, (took, told, partner))
took, told, partner = play(ws, text, [A(kind="talk", target="maren", speech=text)])
check("...and when the reader names her, she answers", took == "interpret" and told == [text], (took, told))
stand(ws, "square")
quiet(ws)
text = "Thanks to Maren we lived"
took, told, partner = play(ws, text, [A(kind="talk", target="", speech=text)])
check(f"(f841) a line that only speaks of her is not hers: {text!r}", asked(text, ws.acting) is False and took == "interpret" and not told,
      (took, told, partner))
stand(ws, "square")
quiet(ws)
text = "I tell Maren to wait"
check("(f841) 'I tell Maren to wait' is said to her as typed, as before f841 (a telling), with a step put to her",
      [(a.who, a.said) for a in ws.mentor_addresses(text, ws.acting)] == [(("maren",), "wait")])
took, told, partner = play(ws, text, [A(kind="wait", summary="waiting")])
check("...so not taken by her ahead of the reader: the reader reads the step", took == "interpret" and not told, (took, told, partner))
stand(ws, "square")
quiet(ws)
text = "Thanks Maren, tinker, how much for the kettle?"
check("(f841) a line that calls her and the tinker reads as typed: the tinker's, not hers", asked(text, ws.acting) is False
      and [a.who for a in ws.mentor_addresses(text, ws.acting)] == [("mald_marhurst",)], ws.mentor_addresses(text, ws.acting))
took, told, partner = play(ws, text, [A(kind="talk", target="mald_marhurst", speech="how much for the kettle?")])
check("...the reader reads it and the tinker answers; she is told nothing", took == "interpret" and not told and partner == "mald_marhurst",
      (took, told, partner))
stand(ws, "square")
quiet(ws)
text = "Thanks Maren, now I head for the board"
got = [(a.who, a.said, a.mine) for a in ws.mentor_addresses(text, ws.acting)]
check("(f841) 'Thanks Maren, now I head for the board': the thanks is hers, the going the player's own", got == [(("maren",), "thanks", "I head for the board")], got)
took, told, partner = play(ws, text, [A(kind="talk", target="maren", speech="Thanks Maren"), A(kind="move", destination="guild_house", summary="heading for the board")])
check("...not taken by her ahead of the reader: the reader reads both, she is thanked and the walk is made", took == "interpret"
      and told == ["Thanks Maren"] and ws.player.location == "guild_house", (took, told, ws.player.location))
stand(ws, "square")
quiet(ws)
ws.player.mentor["introduced"] = False                 # she let go before giving her name: a stranger to this character (f833's walk-off)
check("(f841) while she has not given her name, her forms are her name all the same (mentor_actions FORMS)",
      ws.FORMS == ["maren holt", "maren"] and ws.mentor_with(ws.acting))
took, told, partner = play(ws, "Thanks Maren", TINKER)
check("...so 'Thanks Maren' from one never given it is hers, as f840's rule reads her name", took == "mentor_named_late" and told == ["Thanks Maren"],
      (took, told, partner))
ws.player.mentor["introduced"] = True
stand(ws, "square")
quiet(ws)
text = "Thanks Maren, off to the north gate"
took, told, partner = play(ws, text, TINKER)
check("(f841) said to her only by the forms, a line the leaving took before f841 is still the leaving's: she takes it after every such rule",
      took == "exit" and not told, (took, told))
g.close()

# ---- her reminder: once a place after its wait, never in the guild hall, in the acting character's own record, capped from data
g, ws = game("mentor_addressed_840_remind")
ws.player.guild_rank = "F"
ws.enter("trading_square")
ws.mentor_joined()
check("(the board stage: she waits for them to take the hunt)", mentor.stage(ws.player) == "board")
me = ws.player_of(ws.acting)
check("the stage begins with no place told", me.mentor.get("reminded") == [], me.mentor.get("reminded"))
WAIT = int(M["board_step"].get("remind_after", 0) or 0)
check("the wait is a number in data (mentor.yaml board_step.remind_after)", WAIT > 1, M["board_step"].get("remind_after"))


def ticks(n):
    SAID.clear()
    for _ in range(n):
        ws.mentor_tick()
    return [t for s, t in SAID if s == mentor.NAME or s == M["unnamed"]]


said = ticks(WAIT - 1)
check("in the square, not on the first lines there", said == [], said)
said = ticks(1)
check("...then once, after the wait, in one of the lines she has", len(said) == 1 and said[0] in WAITING, said)
said = ticks(12)
check("...and not again in the square while the stage lasts", said == [], said)
ws.enter("guild_house")
said = ticks(16)
check("never in the guild hall", said == [], said)
ws.enter("parth")
said = ticks(WAIT - 1)
check("lines in the guild hall are not counted: in a second place the wait begins on arriving", said == [], said)
said = ticks(1)
check("...and after it she says it there once", len(said) == 1 and said[0] in WAITING, said)
said = ticks(8)
check("...and not again there", said == [], said)
ws.enter("tilted_plough")
said = ticks(WAIT - 1)
check("passing through a place in fewer lines than the wait, she does not say it there", said == [], said)
ws.enter("parth")
ticks(2)
ws.enter("tilted_plough")
said = ticks(WAIT - 1)
check("...and coming back, the wait there begins again", said == [], said)
said = ticks(1)
check("...said once it is over", len(said) == 1, said)
check("the places told are in the acting character's own mentor record", me.mentor.get("reminded") == ["trading_square", "parth", "tilted_plough"],
      me.mentor.get("reminded"))
cap = int((memory.caps().get("maren") or {}).get("reminded") or 0)
check("the record's cap is in data (memory.yaml maren.reminded), a whole number above 0", cap > 0, memory.caps().get("maren"))
from engine import data_check
check("...and the startup check holds it", data_check.check() == [], data_check.check()[:3])
caps_problems = getattr(data_check, "mentor_caps_problems", lambda MEM=None, MT=None: [])
check("...refusing a cap of 0, or one that is not a whole number", all(caps_problems({"maren": {"chat": 24, "reminded": v}}) for v in (0, -1, 2.5, None, True)))
check("...and a wait of 0, or one that is not a whole number", all(caps_problems(None, {"board_step": {"remind_after": v}}) for v in (0, -1, 2.5, None, True)))
was = dict(memory.caps()["maren"])
memory.caps()["maren"]["reminded"] = 3
ws.enter("watch_tower")
said = ticks(WAIT * 3)
check("at the cap she says it no more, and the record holds no more than the cap", said == [] and len(me.mentor["reminded"]) == 3,
      (said, me.mentor.get("reminded")))
memory.caps()["maren"] = was
ws.player.quests.append(mentor.make_contract(ws.minutes))
ws.mentor_tick()
check("the stage over (the hunt taken), the record of places goes with it", mentor.stage(ws.player) == "hunt" and "reminded" not in me.mentor
      and "waited_at" not in me.mentor, (mentor.stage(ws.player), me.mentor))
g.close()

# ---- doc 45 rule 8: a second character beside the first (simlib.stood_beside), never the scene's own, asked for by id
g, ws = game("mentor_addressed_840_second")
mentor.set_stage(ws.player, "invite")
folk = stand(ws, "guild")
other = simlib.stood_beside(ws, "vessa")
check("(a second character stands behind the scene's player_of)", ws.player_of("vessa") is other and ws.acting != "vessa")
clerk = folk["rosalisa_hill"]
regard.own(clerk, "vessa").name_known = True          # the second knows the clerk's name; the first does not
text = "Rosalisa, what work is there?"
asked = getattr(ws, "mentor_addressed", None) or (lambda text, who="": None)
check("the second's line said to her is hers", asked("Maren, what work is there?", "vessa") is True)
check("the second's line said to another (a name they know) is not hers", asked(text, "vessa") is False)
spoken = [a.who for a in addressing.addressed(text, ws.addressees_here("vessa"))] if "who" in ws.addressees_here.__code__.co_varnames else []
check("...it is the clerk's, by the second's own knowing", spoken == [("rosalisa_hill",)], spoken)
check("...and for the first, who does not know the name, the clerk is not called by it",
      [a.who for a in addressing.addressed(text, ws.addressees_here())] == [], addressing.addressed(text, ws.addressees_here()))
remind = getattr(ws, "mentor_remind", None)
check("her reminder is said for a character by id: mentor_remind", callable(remind))
if callable(remind):
    for rec in (ws.player, other):
        mentor.set_stage(rec, "board")
        rec.mentor.update({"waited": 0, "waited_at": "", "reminded": []})
    other.location = "trading_square"
    ws.player.mentor["reminded"] = ["trading_square"]           # the first was told there already
    SAID.clear()
    for _ in range(int(M["board_step"]["remind_after"])):
        remind("vessa")
    said = [t for s, t in SAID if s in (mentor.NAME, M["unnamed"])]
    check("run for the second, in a place the first was told in, she tells the second", len(said) == 1 and said[0] in WAITING, said)
    check("...the place is on the second's record", other.mentor.get("reminded") == ["trading_square"], other.mentor.get("reminded"))
    check("...and the first's record is as it was", ws.player.mentor.get("reminded") == ["trading_square"] and ws.player.mentor.get("waited") == 0,
          (ws.player.mentor.get("reminded"), ws.player.mentor.get("waited")))

# each question asked for the second by id, with the two records made to differ so that code dropping the id answers wrong
from engine import inventory as inv
ws.player.location = other.location = "guild_house"
mentor.set_stage(ws.player, "")
mentor.set_stage(other, "invite")
check("rule 8: she is with the second (invite) and not with the first (not met)", ws.mentor_with("vessa") is True and ws.mentor_with(ws.acting) is False)
check("...so the second's line to her is hers ahead of the reader, and the same line of the first's is not",
      ws.mentor_spoken_to("Maren, what now?", "vessa") is True and ws.mentor_spoken_to("Maren, what now?", ws.acting) is False)
check("...and so with her name and no comma (f841): 'Thanks Maren!' is hers for the second and not for the first",
      ws.mentor_spoken_to("Thanks Maren!", "vessa") is True and ws.mentor_spoken_to("Thanks Maren!", ws.acting) is False)
got = [a.who for a in ws.mentor_addresses(text, "vessa")]
check("...the clauses of the second's line are read with the names the second knows: the clerk's", got == [("rosalisa_hill",)], got)
check("...and with the first's, the same line calls no one", [a.who for a in ws.mentor_addresses(text, ws.acting)] == [])
READY = "Maren, are you ready?"
mentor.set_stage(ws.player, "hunt")
check("the first on the hunt: the line sets out for the first and not for the second (invite)",
      ws.mentor_sets_out(READY, ws.acting) is True and ws.mentor_sets_out(READY, "vessa") is False)
check("...so it is the hunt's for the first and said to her for the second", ws.mentor_spoken_to(READY, ws.acting) is False
      and ws.mentor_spoken_to(READY, "vessa") is True)
mentor.set_stage(ws.player, "invite")
ws.player.character.inventory = []
other.character.inventory = [inv.make_good("healing_draught", 1)]
TAKE = "Maren, take this healing draught"
found = ws.mentor_addresses(TAKE, "vessa")
check("the second hands her a draught they carry: a deed, read from the second's own pack, and not hers ahead of the reader",
      ws.words_only(TAKE, found, "vessa") is False and ws.words_only(TAKE, found, ws.acting) is True and ws.mentor_spoken_to(TAKE, "vessa") is False)
del ws.player_of
g.close()

# ---- the second character made the scene's own (ws.player swapped, as refused_thing_839 does): typed lines through the real
# intercepts and on_talk, each kept on that character's record and not the first's. Not a rule 8 case: the code reads the acting one.
g, ws = game("mentor_addressed_840_acting")
ws.mentor_talk = lambda text, who="": (TALKED.append(text), real_talk(ws, text, who))[1]
mentor.set_stage(ws.player, "invite")
first_rec = ws.player
quiet(ws)
second_rec = first_rec.model_copy(deep=True)
second_rec.character.id = "vessa"
second_rec.mentor["chat"] = []
ws.player = second_rec
check("(the scene's acting character is now the second, by id)", ws.acting == "vessa" and ws.player_of("vessa") is second_rec)
folk = stand(ws, "guild")
regard.own(folk["rosalisa_hill"], "vessa").name_known = True
took, told, _ = play(ws, "Maren, what work is there?", [A(kind="look")])
check("the second's line to her is hers, through the intercept", took == "mentor_named" and told == ["Maren, what work is there?"], (took, told))
check("...kept in the second's own record (their talk with her, their last talk to her), the first's untouched",
      any(t == "Maren, what work is there?" for _, t in second_rec.mentor.get("chat", [])) and mentor.talked_last(second_rec)
      and not any(t == "Maren, what work is there?" for _, t in first_rec.mentor.get("chat", [])) and not mentor.talked_last(first_rec),
      (second_rec.mentor, first_rec.mentor))
took, told, _ = play(ws, "Did you hear me?", [A(kind="talk", target="", speech="Did you hear me?")])
check("...then the second's unaddressed talk is hers, by the second's own last talk", told == ["Did you hear me?"], (took, told))
took, told, partner = play(ws, "Rosalisa, what work is there?", [A(kind="talk", target="rosalisa_hill", speech="what work is there?")])
check("the second's line to the clerk, by a name only they know, is the clerk's", took == "interpret" and not told and partner == "rosalisa_hill",
      (took, told, partner))
check("...and the second's last talk is now to the clerk, the first's record as it was", not mentor.talked_last(second_rec)
      and not mentor.talked_last(first_rec), (second_rec.mentor, first_rec.mentor))
ws.player = first_rec
ws.store.save_player(first_rec)
check("(the first character acts again)", ws.acting != "vessa")
g.close()

# ---- an older save holding last_voice: the step v18 (storage/migrations.py) drops it, and the mark starts unset
import sqlite3
from storage import migrations
from storage.campaign import CampaignStore, SaveTooNew
check("the step that drops the older mark is step 18, and the save's current version is at or past it", migrations.CURRENT >= 18
      and dict((v, f) for v, _, f in migrations.MIGRATIONS)[18].__name__ == "_v18_maren_talked", migrations.CURRENT)
g, ws = game("mentor_addressed_840_old")
rec = ws.player
mentor.set_stage(rec, "invite")
g.store.save_player(rec)
body = json.loads(g.store.player_text())
body["mentor"] = {**body["mentor"], "last_voice": True}
g.store._players.put(body)                            # as an older save holds it, raw
g.close()
path = simlib.saves_path("mentor_addressed_840_old") / "campaign.db"
db = sqlite3.connect(path)
db.execute("PRAGMA user_version = 17")
db.commit(); db.close()


def raw_player(path):
    con = sqlite3.connect(path)
    try:
        return con.execute("PRAGMA user_version").fetchone()[0], con.execute('SELECT json FROM "players"').fetchone()[0]
    finally:
        con.close()


v, text = raw_player(path)
check("(the save is at 17, its player's mentor record holding last_voice: true as raw JSON)", v == 17 and json.loads(text)["mentor"].get("last_voice") is True)
st = CampaignStore.open_or_create("mentor_addressed_840_old")
back = st.load_player()
backs = sorted(b.name for b in (path.parent / "backups").glob("*.db"))
check("opened, it is brought to the current version, with a backup of it at 17 as for any step", st.version == migrations.CURRENT and len(backs) == 1 and "v17" in backs[0], (st.version, backs))
check("...the key is gone from the stored record and the mark of the player's talk to her is unset",
      "last_voice" not in json.loads(st.player_text())["mentor"] and "last_voice" not in back.mentor and not mentor.talked_last(back)
      and mentor.stage(back) == "invite", back.mentor)
st.close()
was = raw_player(path)
st = CampaignStore.open_or_create("mentor_addressed_840_old")
st.close()
check("a second open changes nothing: the same version, the same record, no second backup",
      raw_player(path) == was and len(list((path.parent / "backups").glob("*.db"))) == 1)
st = CampaignStore.open_or_create("mentor_addressed_840_old")
migrations._v18_maren_talked(st)
body = json.loads(st.player_text())
body.pop("mentor")
st._players.put(body)
migrations._v18_maren_talked(st)
check("the step run again, and on a record with no mentor record, does nothing and stands", "mentor" not in json.loads(st.player_text()))
st.close()
empty = CampaignStore.open_or_create("mentor_addressed_840_noplayer")
check("(a save with no player)", not empty.player_exists())
migrations._v18_maren_talked(empty)
check("...the step stands on a save with no player", not empty.player_exists())
empty.close()
db = sqlite3.connect(path)
db.execute(f"PRAGMA user_version = {migrations.CURRENT + 1}")
db.commit(); db.close()
try:
    CampaignStore.open_or_create("mentor_addressed_840_old")
    refused = False
except SaveTooNew:
    refused = True
check("a save from a newer build is still refused", refused)

print(f"\n{'FAILED: ' + str(len(bad)) if bad else 'all passed'}", file=sys.__stdout__)
sys.exit(1 if bad else 0)
