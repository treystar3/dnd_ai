"""(f836) An authored line's bracket is a slot the engine fills from a character's own record, by id, before the model or the player
reads it; and no authored line holds a bracket the output gate would refuse. Maren said 'use [ability] on the nearest wolf' to two
blind testers (data/world/mentor.yaml, the support beat), the model was told to keep the quoted words exactly, and the gate refuses a
bracketed note: the two contradicted and the brackets shipped.
Held here: the support beat and the caster's beat filled from the character's own ability and spell, by name, on every path to a reader
(the points and the word for word list sent to the model, the line said as written, the free chat's list of commands); a made-up line with
a declared slot through the same function; a character with nothing to fill it reads a whole line with no bracket; only what the fight
would take from that character fills a slot, by the fight's own predicate (a Selfless blessing on oneself, a channel with a bow in hand,
a cost above the pool, a spell of a day cast today are never named); the word for word list taken from the line as written, so a name
with an apostrophe or a long one stays whole; a list with nothing left raises a named error; the startup check (a bracket that is no
declared slot is reported with its file and key, prose before a question mark too, a slot where no reader fills it, aims held to the
fight's own, the damage tag is not reported, the shipped data passes); and rule 8 of doc 45, the line and the chat's commands for a
second character by id.
Run: python tools/sim/slots_836_test.py"""
import sys, random, shutil, re, tempfile
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
import config
import ui.console as uc
SAID = []
uc.put("say", lambda t, s="": SAID.append((s, t)))
uc.put("dialogue", lambda b, s, t, a: SAID.append((s, t)))
uc.put("npc_says", lambda s, t, g="": SAID.append((s, t)))
uc.put("narrate", lambda t: None)
uc.put("note", lambda m, *a, **k: None)
from pathlib import Path
from types import SimpleNamespace as NS
from engine import mentor, data_check, hygiene
from scenes.world import WorldScene
from storage.campaign import CampaignStore, PlayerState
from npc.traits import load_traits
from world.loader import load_world
bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x)
    if not ok: bad.append(n)

try:
    from engine import slots
except ImportError:
    slots = None
check("the slots module is there", slots is not None)

def who(kind, level=1, cid=None):
    c, _ = simlib.make_character(kind, random.Random(2))
    c.level = level
    if cid:
        c.id = cid
    return c

priest, bard, mage, warrior = who("priest"), who("bard"), who("mage"), who("warrior")
first = lambda c: next(a.name for a in __import__("engine.loadout", fromlist=["x"]).prepared(c))
check("the test's characters differ in what the panel lists first", len({first(priest), first(bard), first(mage)}) == 3, (first(priest), first(bard), first(mage)))
LOADOUT = __import__("engine.loadout", fromlist=["x"])
FOE, SELF = {"damage", "control", "influence"}, {"healing", "buff", "defense"}      # what the fight lets an ability be aimed at
def listed(c, effects, mana=False):
    return next((a.name for a in LOADOUT.prepared(c) if a.effect.value in effects and (not mana or a.resource.value == "mana")), None)
foe_of = lambda c: listed(c, FOE)
self_of = lambda c: listed(c, SELF)
def start(c, said=0, seed=5):
    return mentor.line(NS(character=c, mentor={"said": {"start": said}}), "start", seed)
def kit(c, keep):
    """A copy of the character who brings only the abilities `keep` picks (loadout settled again)."""
    c = c.model_copy(deep=True)
    c.actives = [a for a in c.actives if keep(a)]
    c.prepared, c.book_seen = [], []
    return c

# ---- the support beat, every phrasing, for a character with abilities: no bracket, their own ability by name
mine, selfie = foe_of(priest), self_of(priest)
check("the priest has a foe ability and a self ability, and they differ", mine and selfie and mine != selfie, (mine, selfie))
for n in range(4):
    t = mentor.line(NS(character=priest, mentor={}), "start", n)
    check(f"support start, try {n}: no bracket", "[" not in t and "]" not in t, t)
sup = [mentor.line(NS(character=priest, mentor={"said": {"start": k}}), "start", 5) for k in range(2)]
check("one phrasing names their own ability for the wolf and their own for themselves", any(f"use {mine} on the nearest wolf" in t and f"use {selfie} on myself" in t for t in sup), sup)

# ---- another case of the kind: the caster's 'cast [spell]' beat
cast = [mentor.line(NS(character=mage, mentor={"said": {"start": k}}), "start", 5) for k in range(2)]
check("caster start: no bracket either way", all("[" not in t for t in cast), cast)
check("each phrasing names their own spell, and neither names fireball", all(f"cast {first(mage)} at the nearest wolf" in t and "fireball" not in t for t in cast), cast)

# ---- a made-up line with a declared slot goes through the same function
if slots:
    made = "Try 'use [ability] on the nearest wolf' now."
    check("a made-up line is filled from the character's own record", slots.fill(made, bard) == f"Try 'use {first(bard)} on the nearest wolf' now.", slots.fill(made, bard))
    check("...and says the spell for [spell]", slots.fill("Say 'cast [spell] at it'.", mage) == f"Say 'cast {first(mage)} at it'.")
    check("a line with no slot is itself", slots.fill("Guard.", bard) == "Guard.")

# ---- a slot is filled by what the line aims it at (the fight's own reading of an ability's effect)
healer = priest.model_copy(deep=True)
heal = next(a for a in healer.actives if a.effect.value == "healing")
healer.actives = [heal] + [a for a in healer.actives if a is not heal]
healer.prepared, healer.book_seen = [], []
check("the healer's panel lists a heal first", LOADOUT.prepared(healer)[0].name == heal.name)
hs = [start(healer, k, s) for k in range(2) for s in range(4)]
check("a healer is never told to use the heal on a wolf", not any(f"use {heal.name} on the nearest wolf" in t for t in hs) and all("[" not in t for t in hs), hs)
check("...the wolf's slot is their attack, and 'on myself' their heal", any(f"use {foe_of(priest)} on the nearest wolf" in t and f"use {heal.name} on myself" in t for t in hs), hs)
selfonly = kit(priest, lambda a: a.effect.value in SELF)
so = {start(selfonly, k, s) for k in range(2) for s in range(4)}
check("a self ability and no foe ability: the two-slot line drops, the line with no slot is said", so == {mentor.M["lessons"]["start"]["support"][1]}, so)
nofire = {start(mage, k, s) for k in range(2) for s in range(4)}
check("a caster without fireball is never told to cast fireball", all("fireball" not in t.lower() for t in nofire) and all(f"cast {first(mage)} at" in t for t in nofire), nofire)
nofoe = kit(mage, lambda a: a.effect.value in SELF)
check("the mage has mana abilities and none to aim at a foe", nofoe.actives and foe_of(nofoe) is None, [a.name for a in nofoe.actives])
nf = {start(nofoe, k, s) for k in range(2) for s in range(4)}
melee = set(mentor.M["lessons"]["start"]["melee"])
check("a caster with no foe spell hears the fallback build's lines, no bracket", nf and nf <= melee and all("[" not in t for t in nf), nf)
check("the fallback is said in data", mentor.M["slot_fallback"] == {"caster": "melee"})

# ---- nothing to fill it: a whole sentence, no bracket
nothing = who("warrior"); nothing.actives = []; nothing.prepared = []
nospell = who("warrior")                       # a fighter brings techniques and no spell
from core.models import Archetype
nothing.archetype = Archetype.SUPPORT
nospell.archetype = Archetype.MAGE
for label, c in (("a support with no ability", nothing), ("a mage with no spell", nospell)):
    got = {mentor.line(NS(character=c, mentor={"said": {"start": k}}), "start", s) for k in range(2) for s in range(3)}
    check(f"{label}: no bracket in any phrasing", all("[" not in t and "]" not in t for t in got), got)
    check(f"{label}: every line is a whole sentence", all(t.strip()[-1:] in ".!?" and len(t.split()) >= 8 for t in got), got)
if slots:
    check("nothing to fill: the function says so", slots.fill("Say 'use [ability] on it'.", nothing) is None and slots.fill("Say 'cast [spell] at it'.", nospell) is None)
    check("a line that can be said is kept, the one that cannot is left out", slots.fit(["Guard.", "Use [ability] now."], nothing) == ["Guard."])

# ---- a slot is filled only by what the fight would take from that character at its first round (the fight's own predicate)
from core.models import Passive, PowerTier, Effect
FIGHT = __import__("engine.combat", fromlist=["x"])
def fresh(c, **edits):
    """A copy of the character with the abilities named in edits changed ({name: {field: value}}), the loadout settled again."""
    c = c.model_copy(deep=True)
    for a in c.actives:
        for k, v in edits.get(a.name, {}).items():
            setattr(a, k, v)
    c.prepared, c.book_seen = [], []
    return c
def refused(c, name):
    me = FIGHT.fighter_from_character(c.model_copy(deep=True))
    return FIGHT.can_use(me, next(m for m in me.moves if m.name == name))
check("the fight has one predicate for whether it takes an ability, and act_ability asks it",
      hasattr(FIGHT, "refusal") and "refusal(" in Path(FIGHT.__file__).read_text(encoding="utf-8").split("def act_ability(")[1].split("\ndef ")[0])
check("...and the slots ask the same one", slots is not None and "combat.refusal(" in Path(slots.__file__).read_text(encoding="utf-8"))
mend = next(a.name for a in priest.actives if a.effect.value == "healing")
blest = fresh(priest, **{mend: {"effect": Effect.BUFF, "buff": "arcaneward"}})
ward = next(a.name for a in priest.actives if a.effect.value == "defense")
if slots:
    check("a blessing that is theirs to keep fills 'on myself'", slots.fill("'use [selfability] on myself'", blest) == f"'use {mend} on myself'", slots.fill("'use [selfability] on myself'", blest))
    blest.passives = list(blest.passives) + [Passive(id="sf", name="Selfless", description="d", tier=PowerTier.LIGHT, mechanic="selfless", value=1)]
    got = slots.fill("'use [selfability] on myself'", blest)
    check("a Selfless healer is never told to keep a blessing on themselves: the next that lands on them is named", got == f"'use {ward} on myself'", got)
    first_blest = fresh(blest)
    first_blest.actives = sorted(first_blest.actives, key=lambda a: a.name != mend)
    check("...nor told to use it with no one named, though the panel lists it first", LOADOUT.prepared(first_blest)[0].name == mend and
          mend not in (slots.fill("'use [ability]'", first_blest) or "[ability]"), slots.fill("'use [ability]'", first_blest))
    verse = first(bard)
    bow = who("ranger").equipment["main_hand"]
    bowed = fresh(bard, **{verse: {"channel": True}})
    bowed.equipment = {**bowed.equipment, "main_hand": bow}
    check("a channel with a bow in hand is refused by the fight", bool(refused(bowed, verse)), refused(bowed, verse))
    got = slots.fill("'use [foeability] on it'", bowed)
    check("...and never fills a slot: the next ability the fight takes does", got and verse not in got and got != "'use [foeability] on it'", got)
    dear = fresh(mage, **{first(mage): {"rank": 6}})           # a dear spell, and less mana left than it costs
    dear.mana = 50.0
    check("a cost above the pool is refused by the fight", bool(refused(dear, first(mage))), refused(dear, first(mage)))
    got = slots.fill("'cast [spell] at it'", dear)
    check("...and never fills a slot", got and first(mage) not in got, got)
    NOW = 50 * 1440
    named = fresh(mage, **{first(mage): {"cooldown_days": 1}})
    named.spell_days = {next(a.id for a in named.actives if a.name == first(mage)): NOW - 60}
    got = slots.fill("'cast [spell] at it'", named, minute=NOW)
    check("a spell of a day already cast today never fills a slot", got and first(mage) not in got, got)
    check("...the same spell cast three days ago does", slots.fill("'cast [spell] at it'", named, minute=NOW + 3 * 1440) == f"'cast {first(mage)} at it'")
    t = {mentor.line(NS(character=named, mentor={"said": {"start": k}}), "start", 5, minute=NOW) for k in range(2)}
    check("...and her lesson, told the hour, names another", t and all(first(mage) not in x and "[" not in x for x in t), t)
    check("with no hour known, a spell with a day on record is held back (the safe side)", first(mage) not in (slots.fill("'cast [spell] at it'", named) or ""))
    # the hour reaches her commands as a minute on every road to her facts, at every stage (a sentence of hers once took its name)
    nxt = [a.name for a in LOADOUT.prepared(named)][1]
    ASK = "what do I type in a fight, what commands are there?"
    for st in ("hunt", "", "board", "harvest"):
        P = NS(character=named, mentor={"stage": st})
        for when, at, want, gone in (("while the spell is held back", NOW, nxt, first(mage)), ("three days later", NOW + 3 * 1440, first(mage), None)):
            try:
                told = {"facts": mentor.facts(P, "Greywood", ASK, minute=at),
                        "voice_request": mentor.voice_request(P, "Greywood", "a beat", [ASK], minute=at),
                        "chat_prompt": mentor.chat_prompt(P, "Greywood", ASK, minute=at).render()}
                ok = all(f"use {want}" in t and (gone is None or f"use {gone}" not in t) for t in told.values())
                check(f"stage {st or 'none'!r}, {when}: facts, voice_request and chat_prompt name {want} among the commands", ok,
                      {k: v[v.find("COMMANDS"):][:400] for k, v in told.items()})
            except Exception as e:
                check(f"stage {st or 'none'!r}, {when}: facts, voice_request and chat_prompt name {want} among the commands", False, repr(e))
    import pydantic
    COPIES = [0]
    real_copy = pydantic.BaseModel.model_copy
    def counting(self, *a, **k):
        if type(self).__name__ == "Character":
            COPIES[0] += 1
        return real_copy(self, *a, **k)
    pydantic.BaseModel.model_copy = counting
    try:
        slots.fill("'use [foeability] on it', 'use [selfability] on me', 'use [ability]'", priest)
    finally:
        pydantic.BaseModel.model_copy = real_copy
    check("one copy of the character for a line, however many slots it holds", COPIES[0] == 1, COPIES[0])

# ---- an empty list is impossible, and a named error if it comes anyway
if slots:
    keep = mentor.M["lessons"]["start"]["support"]
    mentor.M["lessons"]["start"]["support"] = ["Ready? Say [ability]?"]
    try:
        mentor.line(NS(character=nothing, mentor={}), "start", 5)
        check("a list with nothing left to say raises a named error", False)
    except ZeroDivisionError:
        check("a list with nothing left to say raises a named error, not a division by zero", False)
    except slots.NothingToSay:
        check("a list with nothing left to say raises a named error, not a division by zero", True)
    finally:
        mentor.M["lessons"]["start"]["support"] = keep

# ---- what goes to the model and what is shown, by the real path: the wolves are found, she gives the start lesson
def scene(name, cls, own=None):
    """A campaign at the Greywood on the lesson's hunt, as the character `cls` (own: a record to stand in their place)."""
    g = simlib.campaign(name, cls, seed=5, location="greywood", never_mentor=False)
    w = g.scene
    if own is not None:
        w.player.character = own
    w.narrate = lambda e, t="": None
    w.narrate_with = lambda *a, **k: None
    w.show_exits = lambda *a, **k: None
    mentor.set_stage(w.player, "hunt")
    return w

stub.bot = NS(combat_choice=lambda: {"kind": "attack", "target": "e0"})
stub.a_Narration = lambda u, k: {"text": "The fight rages on."}
SENT = []
def free(pts, musts):
    SENT.append((list(pts), list(musts)))
    return list(pts)
stub.speech = free
w = scene("slots836", "priest")
SENT.clear(); SAID.clear()
config.FREE_MENTOR, config.VOICED_MENTOR = True, True
w.mentor_wolves()
points = " ".join(p for pts, _ in SENT for p in pts)
musts = " ".join(m for _, ms in SENT for m in ms)
shown = " ".join(t for _, t in SAID)
check("the wolves came and she spoke to the model", w.combat is not None and SENT, (w.combat, SENT))
check("the points sent to the model hold no bracket", SENT and "[" not in points, points)
check("the word for word list holds no bracket", SENT and "[" not in musts, musts)
check("what is shown holds no bracket", SAID and "[" not in shown and "]" not in shown, shown)
phrase = [m for _, ms in SENT for m in ms if m.startswith("use ")]
check("the quoted command she must keep is the character's own, whole", phrase and all(m in (f"use {foe_of(priest)} on the nearest wolf", f"use {self_of(priest)} on myself") for m in phrase), phrase)

w = scene("slots836b", "priest")
SENT.clear(); SAID.clear()
config.FREE_MENTOR, config.VOICED_MENTOR = False, False
w.mentor_wolves()
shown = " ".join(t for _, t in SAID)
check("said exactly as written (the model off): no bracket", SAID and "[" not in shown and "]" not in shown and not SENT, shown)
config.FREE_MENTOR, config.VOICED_MENTOR = False, True
stub.voice = lambda lines: lines
w = scene("slots836c", "priest")
SAID.clear(); calls = stub.calls.get("MentorLines", 0)
w.mentor_wolves()
shown = " ".join(t for _, t in SAID)
check("line by line in her words: no bracket", stub.calls.get("MentorLines", 0) > calls and "[" not in shown, shown)
stub.voice = None
config.FREE_MENTOR, config.VOICED_MENTOR = True, True

# ---- her list of commands for a talk (the other road a slotted line takes to the model)
cmds = mentor.facts(w.player, "Greywood", "what do I type in a fight, what commands are there?")
check("the commands she is told hold no bracket", "COMMANDS" in cmds and "[" not in cmds, cmds[-500:])
check("...and name the character's own ability", f"use {first(priest)}" in cmds, cmds[-500:])
lone = who("warrior"); lone.actives = []; lone.prepared = []
w2 = scene("slots836d", "warrior", own=lone)
cmds = mentor.facts(w2.player, "Greywood", "what do I type in a fight, what commands are there?")
check("with no ability the commands still read whole and bracket free", "COMMANDS" in cmds and "[" not in cmds and "attack the nearest wolf" in cmds, cmds[-500:])

# ---- the word for word list is taken from the line as written, then filled: a name cannot cut a quoted command short
odd = fresh(priest, **{foe_of(priest): {"name": "Hunter's Wrath"}, self_of(priest): {"name": "Exceedingly Long Benediction of the Morning Star Rising"}})
w = scene("slots836f", "priest", own=odd)
SENT.clear()
for k in range(2):
    w.player.mentor.setdefault("said", {})["start"] = k
    w.mentor_say(w.mentor_line("start", 5), beat="the wolves are on them; you tell them how to fight")
musts = [m for _, ms in SENT for m in ms]
check("a name with an apostrophe stays whole in the word for word list", "use Hunter's Wrath on the nearest wolf" in musts and "use Hunter" not in musts, musts)
long = "use Exceedingly Long Benediction of the Morning Star Rising on myself"
check("a filled command longer than the quoting's limit is kept (the limit is the line's as written)", len(long) > 60 and long in musts, musts)

# ---- rule 8 of doc 45: the second character's id handed in, their own abilities used, never the scene's
w = scene("slots836e", "priest")
check("the scene's own character stands for its own id", w.acting == w.player.character.id)
if hasattr(w, "mentor_line"):
    bard2 = who("bard", cid="second")
    other = simlib.stood_beside(w, "second", character=bard2)
    before = (list(w.player.character.prepared), dict(w.player.mentor))
    texts = [w.mentor_line("start", 5, "second") for _ in range(2)]
    check("(rule 8) the second character's line names the second's ability", any(f"use {first(bard)} on" in t for t in texts) and not any(first(priest) in t for t in texts), texts)
    check("(rule 8) ...and is theirs: said into their record, the scene's own is as it was", other.mentor.get("said", {}).get("start") == 2 and
          (list(w.player.character.prepared), dict(w.player.mentor)) == before, (other.mentor, w.player.mentor))
    own = [w.mentor_line("start", 5) for _ in range(2)]
    check("(rule 8) with no id it is the acting character's own", any(f"use {first(priest)} on" in t for t in own) and not any(first(bard) in t for t in own), own)
    try:
        w.mentor_line("start", 5, "nobody")
        check("(rule 8) an id the scene holds no one for is refused", False)
    except ValueError:
        check("(rule 8) an id the scene holds no one for is refused", True)
    REQ = []
    real_request = mentor.speech_request
    mentor.speech_request = lambda *a, **k: REQ.append(real_request(*a, **k)) or REQ[-1]
    try:
        w.mentor_say("What do I type in a fight, which commands are there for me, and how do I use what I have?", beat="the player asks how to fight", who="second")
    finally:
        mentor.speech_request = real_request
    told = REQ[-1] if REQ else ""
    check("(rule 8) the chat's commands said for the second character name the second's ability, not the scene's own",
          "COMMANDS" in told and f"use {first(bard)}" in told and f"use {first(priest)}" not in told, told[-600:])
    # the chat itself (mentor_talk) for the second character: her facts and what she remembers are theirs
    ASKED = []
    real_prompt = mentor.chat_prompt
    mentor.chat_prompt = lambda *a, **k: ASKED.append(real_prompt(*a, **k)) or ASKED[-1]
    mine_before = [list(x) for x in w.player.mentor.get("chat", [])]
    try:
        w.mentor_talk("What do I type in a fight? Which commands are there for me?", who="second")
    finally:
        mentor.chat_prompt = real_prompt
    told = ASKED[-1].render() if ASKED else ""
    check("(rule 8) mentor_talk for the second character: the commands in her prompt name the second's ability, not the scene's own",
          "COMMANDS" in told and f"use {first(bard)}" in told and f"use {first(priest)}" not in told, told[told.find("COMMANDS"):][:400])
    check("(rule 8) ...and the talk is remembered in the second's record, the scene's own is as it was",
          any("Which commands" in t for _, t in other.mentor.get("chat", [])) and [list(x) for x in w.player.mentor.get("chat", [])] == mine_before,
          (other.mentor.get("chat"), w.player.mentor.get("chat")))
    # a line_from caller for the second character: the troll's refusal, its list holding a made-up slotted line (a copy of the data)
    keep_no_talk = mentor.M["troll_combat"]["no_talk"]
    mentor.M["troll_combat"]["no_talk"] = ["It won't listen. Use [foeability] on it instead.", "It's a troll. Hold your ground."]
    real_combat, real_voiced = w.combat, config.VOICED_MENTOR
    w.combat, config.VOICED_MENTOR = NS(fight=NS(mentor_troll=True)), False
    mine_from = w.player.mentor.get("said", {}).get("_from")
    SAID.clear()
    try:
        w.mentor_refuse("talk", who="second")
    finally:
        w.combat, config.VOICED_MENTOR = real_combat, real_voiced
        mentor.M["troll_combat"]["no_talk"] = keep_no_talk
    shown = " ".join(t for _, t in SAID)
    check("(rule 8) a line_from caller (mentor_refuse) for the second character fills the slot from the second's record",
          f"Use {foe_of(bard)} on it" in shown and "[" not in shown, shown)
    check("(rule 8) ...and turns the second's rotation, not the scene's own", other.mentor.get("said", {}).get("_from") == 1 and
          w.player.mentor.get("said", {}).get("_from") == mine_from, (other.mentor.get("said"), w.player.mentor.get("said")))
    del w.player_of
else:
    check("the scene's line is asked by a character's id (mentor_line)", False)
if slots:
    second = who("bard", cid="second")
    check("(rule 8) the function filled for a second character is that character's", slots.fill("'use [ability]'", second) == f"'use {first(bard)}'" and
          slots.fill("'use [ability]'", priest) == f"'use {first(priest)}'")

# ---- line_from fills a slotted line like a lesson (a made-up line under a line_from key, on a copy of the data)
if slots:
    troll = ["It won't listen. Use [foeability] on it instead.", "It's a troll. Hold your ground."]
    got = [mentor.line_from(NS(character=priest, mentor={}), troll) for _ in range(1)]
    check("line_from: filled for a character who has the ability", got == [f"It won't listen. Use {foe_of(priest)} on it instead."], got)
    rec = NS(character=nothing, mentor={})
    got = {mentor.line_from(rec, troll) for _ in range(3)}
    check("line_from: dropped for one who has not (the plain line every time)", got == {"It's a troll. Hold your ground."}, got)
    try:
        mentor.line_from(NS(character=nothing, mentor={}), troll[:1])
        check("line_from: NothingToSay when the list empties", False)
    except slots.NothingToSay:
        check("line_from: NothingToSay when the list empties", True)

# ---- what a second character's flight from the troll is told today (services/fight.py): the fight holds the second's character but
# not their record, and line_from turns the record's rotation, so the line comes from the scene's own record (rule 2, pinned)
from engine import battlefield_builder as _bb, combat as _C
from scenes import combat_scene as _cs
from services.fight import FightSpec, RoundIntent
g = simlib.campaign("slots836g", cls="warrior", seed=836, location="south_fields")
ws = g.scene
ws.enter("south_fields")
c2, _ = simlib.make_character("mage", random.Random(5))
c2.id, c2.name = "p2", "Second"
svc = _cs.service_of(ws, random.Random(11))
svc.characters = [ws.player.character, c2]
wolf = ws.world.bestiary["wolf"]
fight, _ = svc.begin(FightSpec(creature=wolf, enemies=[_C.fighter_from_creature(wolf, 1, "normal", "e1", "wolf 1", "near")],
                               battlefield=_bb.duel_ground(), place="the test ground"))
fight.mentor_troll = True
from_before = ws.player.mentor.get("said", {}).get("_from", 0)
BLOCKED = []
real_blocked = _C.act_flee_blocked
_C.act_flee_blocked = lambda f, why, who: (BLOCKED.append((who.id, why)), real_blocked(f, why, who))[1]
try:
    svc.round(fight, RoundIntent(kind="flee", actor="p2", words="I run"))
finally:
    _C.act_flee_blocked = real_blocked
check("(pinned) a second character's flight from the troll is told a run_fail line, turned on the scene's own record",
      BLOCKED and BLOCKED[0][0] == "p2" and BLOCKED[0][1] in mentor.M["troll_combat"]["run_fail"]
      and ws.player.mentor.get("said", {}).get("_from") == from_before + 1, (BLOCKED, ws.player.mentor.get("said")))

# ---- every key slots.yaml says is read through the filler is read only there: a scan of the game's code
import ast, yaml
sys.path.insert(0, "tools/sim")
from game_files import game_files
FILLED = yaml.safe_load(Path("data/rules/slots.yaml").read_text(encoding="utf-8")).get("filled_at", {})
PATHS = [tuple(k.split(".")) for keys in FILLED.values() for k in keys]
def chain(node):
    """The keys a subscript chain reads, outermost last: a constant, both constants of an if-else, or '*' for anything else."""
    keys = []
    while isinstance(node, ast.Subscript):
        k = node.slice
        if isinstance(k, ast.Constant) and isinstance(k.value, str):
            keys.append({k.value})
        elif isinstance(k, ast.IfExp) and all(isinstance(b, ast.Constant) for b in (k.body, k.orelse)):
            keys.append({k.body.value, k.orelse.value})
        else:
            keys.append({"*"})
        node = node.value
    return keys[::-1]
def reaches(keys, path):
    return len(keys) >= len(path) and all("*" in k or seg in k for k, seg in zip(keys, path))
def fillers(trees):
    """The functions that fill: each that calls slots.fit or slots.fill (or, in engine/slots.py, fit or fill), found in the code, not listed."""
    found = set()
    for f, t in trees.items():
        own = Path(f).as_posix().endswith("engine/slots.py")
        for fn in ast.walk(t):
            if isinstance(fn, ast.FunctionDef) and any(isinstance(c, ast.Call) and (
                    (isinstance(c.func, ast.Attribute) and c.func.attr in ("fit", "fill") and getattr(c.func.value, "id", "") == "slots")
                    or (own and isinstance(c.func, ast.Name) and c.func.id in ("fit", "fill"))) for c in ast.walk(fn)):
                found.add(fn.name)
    return found
trees = {str(f): ast.parse(Path(f).read_text(encoding="utf-8")) for f in game_files()}
FILL = fillers(trees)
check("the scan finds the fillers in the code: line, line_from and facts among them", {"line", "line_from", "facts"} <= FILL, sorted(FILL))
def read_outside(trees, paths):
    out = []
    for f, t in trees.items():
        parents = {}
        for n in ast.walk(t):
            for c in ast.iter_child_nodes(n):
                parents[c] = n
        for n in ast.walk(t):
            if not isinstance(n, ast.Subscript) or isinstance(parents.get(n), ast.Subscript):
                continue                                              # the outermost of a chain only
            keys = chain(n)
            if not any(reaches(keys, p) for p in paths) or keys[0] == {"*"}:
                continue
            up, fine = parents.get(n), False
            while up is not None and not fine:
                if isinstance(up, ast.Call) and getattr(up.func, "attr", getattr(up.func, "id", "")) in FILL and n in ast.walk(up):
                    fine = True                                       # handed to a filler
                if isinstance(up, ast.FunctionDef) and up.name in FILL:
                    fine = True                                       # read inside a filler
                up = parents.get(up)
            if not fine:
                out.append(f"{f}:{n.lineno}")
    return out
bad_reads = read_outside(trees, PATHS)
check("every key slots.yaml filled_at names is read only inside a filler or handed straight to one", not bad_reads, bad_reads)
planted = {"planted.py": ast.parse('from engine import mentor\nM = mentor.M\ndef show():\n    return M["lessons"]["start"]["support"][0]\n'
                                   'def show2():\n    return mentor.line_from(P, M["board_step"]["waiting"])\n'
                                   'def show3():\n    return M["board_step"]["waiting"][0]\n')}
got = read_outside(planted, PATHS)
check("...and the scan names a key read directly, with its file and line, and passes one handed to a filler", got == ["planted.py:4", "planted.py:8"], got)

# ---- the startup check
import yaml
TABLE = yaml.safe_load(Path("data/rules/slots.yaml").read_text(encoding="utf-8"))["fills"] if Path("data/rules/slots.yaml").exists() else {"ability": {}}
AIMS = yaml.safe_load(Path("data/rules/slots.yaml").read_text(encoding="utf-8")).get("aims", {}) if Path("data/rules/slots.yaml").exists() else {}
SHIPPED = yaml.safe_load(Path("data/rules/slots.yaml").read_text(encoding="utf-8")).get("filled_at", {}) if Path("data/rules/slots.yaml").exists() else {}
def D(root=None, where=None, aims=None):
    """The check's problems; for a made-up root, every top key of world/x.yaml but `notes` is read through the filler unless `where` says."""
    if not hasattr(data_check, "slot_problems"):
        return ["no slot_problems"]
    if root is not None and where is None:
        x = root / "world" / "x.yaml"
        where = {"world/x.yaml": [k for k in (yaml.safe_load(x.read_text(encoding="utf-8")) or {}) if k != "notes"]} if x.exists() else {}
    try:
        return data_check.slot_problems() if root is None else data_check.slot_problems(root=root, table=TABLE, aims=aims or AIMS, where=where)
    except TypeError as e:
        return [f"slot_problems takes no `where`: {e}"]
check("the check exists", hasattr(data_check, "slot_problems"))
tmp = Path(tempfile.mkdtemp(prefix="slots836_", dir=str(simlib.saves_path())))
def data(files: dict) -> Path:
    root = tmp / f"d{len(list(tmp.iterdir()))}"
    for rel, text in files.items():
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    return root
got = D(root=data({"world/x.yaml": 'lessons:\n  start:\n    - "Say \'use [thing] on it\'. Or guard, or step back, or wait."\n    - "Guard."\n'}))
check("an undeclared bracket is reported with its file and key", any("world/x.yaml" in p and "lessons.start" in p and "[thing]" in p for p in got), got)
got = D(root=data({"world/x.yaml": 'a: "Name it: [thing]"\n'}))
check("...even a bare one at the end of a line, which the gate's own test lets by", any("[thing]" in p for p in got) and not hygiene.NOTE.search("Name it: [thing]"), got)
got = D(root=data({"world/x.yaml": 'a: "Say [ability] now."\n'}))
check("a slotted line standing alone in its list is reported: nothing to say when nothing fills it", any("world/x.yaml" in p and "no line without a slot" in p for p in got), got)
got = D(root=data({"world/x.yaml": 'a:\n  - "Say [ability] now."\n  - "Guard."\n'}))
check("a declared slot with a line to fall back on is fine", got == [], got)
got = D(root=data({"world/x.yaml": 'slot_fallback: {caster: melee}\nlessons:\n  caster:\n    - "Say [ability] now."\n  melee:\n    - "Guard."\n'}))
check("a build whose lines all hold a slot is fine when it falls back to a build that has one without", got == [], got)
got = D(root=data({"world/x.yaml": 'slot_fallback: {caster: melee}\nlessons:\n  caster:\n    - "Say [ability] now."\n  melee:\n    - "Say [spell] now."\n'}))
check("...and reported when the build it falls back to has none", len(got) >= 1 and any("lessons.caster" in p for p in got), got)
got = D(root=data({"world/x.yaml": 'lessons:\n  caster:\n    - "Say [ability] now."\n  melee:\n    - "Guard."\n'}))
check("...and reported with no fallback declared", any("lessons.caster" in p and "slot_fallback" in p for p in got), got)
got = D(root=data({"world/x.yaml": 'a:\n  - "Say \'cast fireball at the wolf\' now."\n  - "Say \'use the key\' or \'use\' it."\n  - "Say \'cast [spell] at it\'."\n  - "Guard."\n'}))
check("a command naming an ability outright is reported, with its file and key", len(got) == 1 and "world/x.yaml a" in got[0] and "fireball" in got[0], got)
got = D(root=data({"world/x.yaml": 'a: "The blow lands [h3] and the wolf reels [h4]."\n'}))
check("the damage marker is not reported", got == [], got)
got = D(root=data({"world/x.yaml": 'a: "[h3_extra] and [what is this thing] and [a/b]"\n'}))
check("the gate's own refused notes are reported", len(got) == 1 and "world/x.yaml" in got[0], got)
got = D(root=data({"world/x.yaml": 'p: "\\\\b(?:coin|gold)[^.!?;]{0,40}\\\\bhand\\\\b"\nq: "^[aeiou]{2}"\nj: \'Answer as ["a", "b"] or []\'\n'}))
check("a pattern the engine compiles and a JSON example are not words (the rule that scopes the check)", got == [], got)
got = D(root=data({"world/x.yaml": 'a: "Will you cast [spel]?"\n'}))
check("prose with a bracket before a question mark is words, not a pattern: '[spel]?' is reported", any("[spel]" in p for p in got), got)
got = D(root=data({"world/x.yaml": 'a:\n  - "Ready? Say [ability]?"\n'}))
check("a list holding only a slotted question is reported (it would leave nothing to say)", any("world/x.yaml a" in p and "no line without a slot" in p for p in got), got)
got = D(root=data({"world/x.yaml": 'notes:\n  floor_potion: "Drink it, then [ability]."\n'}))
check("a declared slot where no reader fills it is refused, with its file and key", any("world/x.yaml notes.floor_potion" in p and "filled_at" in p for p in got), got)
got = D(root=data({"world/mentor.yaml": 'lessons:\n  floor_potion: "Drink it, then [ability]."\n  start:\n    support:\n      - "Say [ability]."\n      - "Guard."\n'}),
        where={k: v for k, v in SHIPPED.items() if k == "world/mentor.yaml"} or {"none": []})
check("...by the shipped declaration: Maren's console note is not filled, her lesson is", any("lessons.floor_potion" in p and "filled_at" in p for p in got)
      and not any("lessons.start" in p and "filled_at" in p for p in got), got)
got = D(root=data({"world/x.yaml": 'a: "Guard."\n'}), where={"world/x.yaml": ["a", "b.c"], "world/none.yaml": ["a"]})
check("a declared place that is not in the data is reported", any("b.c" in p for p in got) and any("none.yaml" in p for p in got), got)
got = D(root=data({"world/x.yaml": 'a: "Guard."\n'}), aims={"foe": AIMS.get("foe"), "self": ["healing"]})
check("what a slot may aim at oneself is held to the fight's own (engine/combat.py SELF_EFFECTS)", any("aims.self" in p for p in got), got)
got = D(root=data({"world/x.yaml": 'a: "Say \'use rope\' to climb."\n'}))
check("a command that may name an item is reported without advising a spell slot", len(got) == 1 and "[spell]" not in got[0] and "item" in got[0], got)
check("the command check says what it cannot see", all(w in (data_check.slot_problems.__doc__ or "") for w in ("double quotes", "other verbs", "unquoted")))
got = D(root=data({"replay/x.yaml": 'a: "Say [thing]"\n', "measured/y.yaml": 'a: "Say [thing]"\n'}))
check("recordings and measurements are not read", got == [], got)
check("the shipped data passes", D() == [], D()[:5])
check("the startup check holds it", "slot_problems()" in Path(data_check.__file__).read_text(encoding="utf-8").split("def check()")[1].split("\ndef ")[0])
if slots:
    import yaml
    declared = set(slots.S)
    text = Path("data/rules/slots.yaml").read_text(encoding="utf-8")
    check("the slots are declared once, in data", {"ability", "spell"} <= declared and "ability" in text and slots.S["ability"].get("resource"), declared)
shutil.rmtree(tmp, ignore_errors=True)

print("\nFAILED: " + ", ".join(bad) if bad else "\nALL PASS")
sys.exit(1 if bad else 0)
