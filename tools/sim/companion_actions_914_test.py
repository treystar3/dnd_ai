"""(f914) An action said after words to a companion is still done (docs/design/84_phone_trial_fixes.md, B1).

Found in the owner's phone trial of 2026-12-10: after a hired companion spoke, "Just for the raw silver it's probably worth something. I add
the silver wire to my inventory" was taken whole as talk to the companion (handled_by "hire"): the reader never saw it, nothing was put in
the pack, and the companion answered as if it had been. Two gaps let it through. A follow-up line naming no one was judged by its opening
alone (action_line, engine/actions.py first_person_action), so a deed later in it was never seen; and a speech tag ("I add") was a tag
whatever came after it, so "I add the rope to my pack" counted as speech even in a line that names the companion.
Held here, on lines unlike the owner's:
- a follow-up is read as a named line's own part is: each sentence outside its quotes, and the part addressing's split gives as the
  player's (", I", "and I", "then I"). "Right. I draw my sword", "I agree. I add the rope to my pack", "Okay, I pocket the silver wire.",
  "Sure, I add the wire to my pack." and "Good call. Then I pocket the wire." go to the reader whole; "I agree.", "I think so.", "What do
  you make of it?" and 'Yes. "I'll take it," I say.' stay the companion's;
- a clause is a speech tag only when every verb in it is a tag verb (SAYING) and the rest is who it is said to and how, or the words
  said after a comma or colon: "I laugh, and draw my sword.", "I sigh, grab the rope and climb down.", "I whisper to her and slip into
  the alley.", "I nod, then pick up the wire." and "I say a quick prayer and light the torch" are deeds, as are "I add the rope to my
  pack" and "I answer the door" beside words to the companion; "I nod.", "I smile and nod.", "I laugh with her", "I add, it was a long
  night" (named or not), '"Mira, are you hurt?" I ask.' and "I nod at her" stay theirs;
- a question asked or told, or a thought, is words and the reading goes on to the next part, so "I ask what it's worth and pocket the
  wire.", "I ask if she's ready and draw my sword.", "I suppose it's worth a few coins, so I pocket the wire.", "I don't know, I'll
  pocket the wire for now.", "I guess so, I'll pocket it then." and "I think so, then pocket the wire." are the reader's, while "I
  think so." alone stays theirs; a word in -ing after a tag is how it is said ('"Mira, are you hurt?" I ask, kneeling beside her.',
  '"Where now?" I ask, frowning.') and a greeting is what is said ("I say hello."), both theirs;
- the same on Maren's path (mentor_spoken_to, through words_only);
- "Mira, good work. I head to the smithy." goes to the reader, as before (a guard);
- the acting character's party only: the second character made the scene's own, with a companion of their own; a follow-up goes on
  with their companion and never the first's, and their companion's line holding a deed is the reader's;
- through whole turns: the reader is handed the whole line and the step it reads runs, and the companion does not take it; a pure chat
  follow-up is the companion's and the reader is not asked;
- the small words the rule reads are data (interpret.yaml tag_who, speech_opens, tag_joins), and the startup check refuses each of the
  three that is empty or holds what is not one lower case word.
Run: python tools/sim/companion_actions_914_test.py"""
import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 914)
simlib.install(stub)
simlib.quiet_console()
import config
import ui.console as uc
uc.put("status_block", lambda *a, **k: None)
LOGS = simlib.saves_path("companion_actions_914_logs")
LOGS.mkdir(parents=True, exist_ok=True)
for key, fn in (("TURN_LOG_PATH", "turns.jsonl"), ("CRASH_LOG_PATH", "crash.log"), ("PULSE_LOG_PATH", "pulse.jsonl"),
                ("LOG_PATH", "llm_calls.jsonl"), ("SESSION_STATS_PATH", "sessions.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl")):
    setattr(config, key, str(LOGS / fn))
config.AUDIT_ENABLED = False                          # the plan runs as the stub reads it: what matters is who took the line
from engine import mentor
from llm.contracts import ActionIntent as A

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def hire(hid, name):
    return {"id": hid, "name": name, "role": "fighter", "level": 3, "rank": "F", "blurb": "a sellsword", "permanent": True, "base_level": 3,
            "hired_at": 10, "bond": 20, "quirks": {}, "motive": "coin", "temper": ["dry"], "said": [], "memories": []}


g = simlib.campaign("companion_actions_914", seed=914, turn=4, location="trading_square")
ws, store = g.scene, g.store
ws.enter("trading_square")
ws.player.party = [hire("h1", "Mira Holt")]
ws.player.party_mode = "with"


def taken(line, after=""):
    """Who takes the line ahead of the reader: the hire's first name, or 'reader'. after: the hire who spoke on the line before."""
    ws._hire_last = (after, store.meta.turn - 1) if after else None
    m = ws.hire_wants_talk(line)
    return m["name"].split()[0] if m else "reader"


def says(want):
    return "the reader's" if want == "reader" else f"{want}'s"


READER = "reader"
FOLLOW = [("Right. I draw my sword", READER), ("I agree. I add the rope to my pack", READER),
          ("Okay, I pocket the silver wire.", READER), ("Sure, I add the wire to my pack.", READER), ("Good call. Then I pocket the wire.", READER),
          ("I laugh, and draw my sword.", READER), ("I sigh, grab the rope and climb down.", READER),
          ("I whisper to her and slip into the alley.", READER), ("I nod, then pick up the wire.", READER),
          ("I say a quick prayer and light the torch", READER),
          ("I agree.", "Mira"), ("I think so.", "Mira"), ("What do you make of it?", "Mira"), ("I add, it was a long night.", "Mira"),
          ('Yes. "I\'ll take it," I say.', "Mira"), ("I nod.", "Mira"), ("I smile and nod.", "Mira"), ("I laugh with her", "Mira")]
# (the third round) after a question asked or told, or a thought, the reading goes on; a word in -ing after a tag, and a greeting, are words
ON = [("I ask what it's worth and pocket the wire.", READER), ("I ask if she's ready and draw my sword.", READER),
      ("I suppose it's worth a few coins, so I pocket the wire.", READER), ("I don't know, I'll pocket the wire for now.", READER),
      ("I guess so, I'll pocket it then.", READER), ("I think so, then pocket the wire.", READER)]
HOW = ['"Are you hurt?" I ask, kneeling beside her.', '"Where now?" I ask, frowning.', "I say hello."]
FOLLOW += ON + [(line, "Mira") for line in HOW] + [("I think we press on soon enough, friend", "Mira"), ("I don't know, honestly.", "Mira")]
NAMED = [("Good point, Mira. I add the rope to my pack.", READER), ("Mira, wait. I answer the door.", READER),
         ("Thanks, Mira. I laugh, and draw my sword.", READER), ("Thanks, Mira. I say a quick prayer and light the torch.", READER),
         ("Mira, good work. I head to the smithy.", READER),
         ("Good point, Mira. I add, it was a long night.", "Mira"), ("Good point, Mira. I add: it was a long night.", "Mira"),
         ('"Mira, are you hurt?" I ask.', "Mira"), ("Thanks, Mira. I nod at her.", "Mira"), ("Thanks, Mira. I smile and nod.", "Mira"),
         ('"Mira, are you hurt?" I ask, kneeling beside her.', "Mira"), ("Mira, there you are. I say hello.", "Mira")]

# ---- the intercept's decision: a follow-up read as a named line's own part, and a tag only when every verb is one
for line, want in FOLLOW:
    got = taken(line, after="Mira Holt")
    check(f"after she spoke, {line!r} is {says(want)}", got == want, got)
for line, want in NAMED:
    got = taken(line)
    check(f"named, {line!r} is {says(want)}", got == want, got)


# ---- whole turns, the reader stubbed: the deed is read and done, the chat is hers
def rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()] if p.exists() else []


READ, RAN, HERS = [], [], []
ws.hire_talk = lambda m, t, **k: HERS.append((m["name"], t))
ws.on_other = lambda intent, text: RAN.append((intent.summary, text))


def play(line, summary):
    """One whole turn of a line typed straight after she spoke. (handled_by, what the reader was handed, the steps run, what she took)."""
    READ.clear(); RAN.clear(); HERS.clear()
    ws.interpret = lambda t, hint="": READ.append(t) or [A(kind="other", summary=summary)]
    ws._hire_last = ("Mira Holt", store.meta.turn - 1)
    n = len(rows())
    ws.play(line)
    got = rows()[n:]
    return (got[-1]["handled_by"] if got else "nothing"), list(READ), list(RAN), list(HERS)


for line, summary in (("Right. I draw my sword", "draws a sword"), ("I agree. I add the rope to my pack", "puts the rope in the pack"),
                      ("Okay, I pocket the silver wire.", "pockets the wire")):
    by, read, ran, hers = play(line, summary)
    check(f"a turn of {line!r} after she spoke is the reader's, handed the whole line, and its step is done; she takes nothing",
          by == "interpret" and read == [line] and [s for s, _ in ran] == [summary] and not hers, (by, read, ran, hers))
by, read, ran, hers = play("What do you make of it?", "looks around")
check("a turn of 'What do you make of it?' after she spoke is hers, and the reader is not asked",
      by == "hire" and not read and not ran and hers == [("Mira Holt", "What do you make of it?")], (by, read, ran, hers))
del ws.hire_talk, ws.on_other, ws.interpret

# ---- the acting character's party only: a second character made the scene's own, with a companion of their own
first_rec = ws.player
second_rec = first_rec.model_copy(deep=True)
second_rec.character.id = "vessa"
second_rec.party = [hire("h2", "Tamsin Reed")]
ws.player = second_rec
check("(the scene's acting character is now the second, by id, with Tamsin; the first keeps Mira)",
      ws.acting == "vessa" and [m["name"] for m in ws.player_of("vessa").party] == ["Tamsin Reed"]
      and [m["name"] for m in first_rec.party] == ["Mira Holt"])
for line, after, want in (("Sure, I pocket the coin.", "Tamsin Reed", READER), ("What do you make of it?", "Tamsin Reed", "Tamsin"),
                          ("I smile and nod.", "Tamsin Reed", "Tamsin"), ("What do you make of it?", "Mira Holt", READER)):
    got = taken(line, after=after)
    check(f"the second's line after {after} spoke, {line!r}, is {says(want)}", got == want, got)
for line, want in (("Tamsin, good work. I add the rope to my pack.", READER), ("Tamsin, thanks. I smile and nod.", "Tamsin"),
                   ("Mira, thanks.", READER)):
    got = taken(line)
    check(f"the second's named line {line!r} is {says(want)} (the first's companion is not theirs)", got == want, got)
ws.player = first_rec
check("(the first character acts again)", ws.acting != "vessa")

# ---- Maren's path: the same words_only, so the same rule
ws.player.party = []
ws.player.mentor.pop("never", None)
mentor.set_stage(ws.player, "hunt")
check("(she is with the player)", ws.mentor_with(ws.acting) and ws.mentor_spoken_to("Maren, how far is it?", ws.acting))
for line, want in (("Maren, good work. I sigh, grab the rope and climb down.", False), ("Thanks, Maren. I add the pelts to my pack.", False),
                   ("Thanks, Maren. I smile and nod.", True), ("Good point, Maren. I add, it was a long night.", True),
                   *((f"Good point, Maren. {line}", False) for line, _ in ON),
                   ('"Maren, where now?" I ask, frowning.', True), ('"Maren, are you hurt?" I ask, kneeling beside her.', True),
                   ("Thanks, Maren. I say hello.", True)):
    got = ws.mentor_spoken_to(line, ws.acting)
    check(f"to Maren, {line!r} is {'hers' if want else 'the reader' + chr(39) + 's'}", got is want, got)

# ---- the small words live in data (interpret.yaml tag_who, speech_opens, tag_joins), checked at startup
from engine import candidates, data_check
from scenes.party_actions import PartyActions
check("said_only's small words are interpret.yaml's", PartyActions.TAG_WHO == frozenset(candidates.I["tag_who"])
      and PartyActions.SPEECH_OPENS == frozenset(candidates.I["speech_opens"]) and PartyActions.TAG_JOINS == tuple(candidates.I["tag_joins"]))
got = data_check.check()
check("the startup check finds the shipped lists in order", got == [], got)
kept = {k: candidates.I[k] for k in ("tag_who", "speech_opens", "tag_joins")}
candidates.I.update(tag_who=["Him"], speech_opens=[], tag_joins=["and then"])
got = [p for p in data_check.check() if "f914" in p]
candidates.I.update(kept)
check("...and refuses each of the three that is empty or holds what is not one lower case word", len(got) == 3, got)

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
