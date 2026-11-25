"""(f825) A line in which nothing was said leaves no claim in a person's memory (docs/design/42 row R4). What was said aloud is decided
once for the step (scenes/markup.py spoken()); a person still answers a line that is all deed, but what means "the player said this"
reads the words said: no told row, no promise heard, no name given (knows_as), nothing a bystander overhears, no deal, audience, Orenna
or clue told from words inside asterisks; a hire keeps no fact or promise from it and Maren no "They told me". Words said in quotes beside
a deed are kept as before, and a name that is only in the deed is not; plain indirect speech is something said, as before. The stub's
replies carry every claim field each time, so what is under test is the engine's guard, not what the model chose to send.
Run: python tools/sim/unsaid_825_test.py"""
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 825)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from engine import law, mentor, operation, orenna, regard
from engine import reply as reply_rules
from npc.models import NPC

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


ASKED: list = []                       # (title, the format's properties) of every reply asked
ASKED_TEXT: list = []                  # ...and what each was asked, whole
real = simlib.below()


def chat(**k):
    t = k["format"].get("title")
    if t in ("NPCReply", "NPCDecision", "NPCSpeech", "CompanionReply", "MentorReply"):
        ASKED.append((t, set((k["format"].get("properties") or {}))))
        ASKED_TEXT.append(" ".join(str(m.get("content", "")) for m in k["messages"]))
    return real.chat(**k)


spy = simlib.stand_in(chat=chat, embed=None)
law.fights_back = lambda *a, **k: False        # a forced line under test is about what is remembered, not a brawl

PLACE = "tilted_plough"
game = simlib.campaign("unsaid_825", seed=825, location=PLACE, minutes=700)
ws, store = game.scene, game.store
ws.enter(PLACE)
from engine import routines
routines.away = lambda *a, **k: False
PEOPLE = {"u1": "Corra Wend", "u2": "Tobin Fell", "u3": "Hesk Moran", "u4": "Ilse Varrow", "u5": "Deme Royle", "u6": "Pell Ostry"}
for pid, name in PEOPLE.items():
    store.save_npc(NPC(id=pid, name=name, people="human", role="farmer", location=PLACE))


def gather(*ids):
    """Everyone named here, each freshly loaded, and nobody else."""
    ws.present = [store.load_npc(i) for i in ids]
    ws.end_conversation()
    ws.__dict__.pop("_hire_last", None)


CLAIMS = {"remember": "The stranger owes a debt and means to settle it.", "learned_player_name": "Sefa",
          "they_promised": "to pay back the debt by the full moon"}


def claims_of(pid):
    me = ws.acting
    return {"told": [r["text"] for r in simlib.remembered(store, pid, kind="told", source=me)],
            "promise": [r["text"] for r in simlib.remembered(store, pid, kind="promise_heard", source=me)],
            "heard": [r["text"] for r in simlib.remembered(store, pid, kind="heard", source=me)],
            "knows_as": regard.of(store.load_npc(pid), me).knows_as, "heard_of": dict(regard.of(store.load_npc(pid), me).heard_of or {})}


def talk(pid, text, speech="", extra=None, **step):
    ASKED.clear(); ASKED_TEXT.clear()
    stub.plan = [{"kind": "talk", "target": pid, "speech": speech, **step}]
    stub.reply_extra = dict(CLAIMS if extra is None else extra)
    stub.decide_extra = {"intent": "small_talk", "learned_name": stub.reply_extra.get("learned_player_name", ""),
                         "remember": stub.reply_extra.get("remember", ""), "they_promised": stub.reply_extra.get("they_promised", "")}
    ws.turn(text)
    stub.plan, stub.reply_extra, stub.decide_extra = None, None, None


# ---- 1. stage directions alone, to a townsperson, a bystander beside them
gather("u1", "u2")
STAGE = "*I lean on the counter and tell Corra my name is Sefa, and that I will pay her back by the full moon*"
talk("u1", STAGE)
c, by = claims_of("u1"), claims_of("u2")
seen = regard.of(store.load_npc("u1"), ws.acting)
check("1. all deed: the person still answers the line", any(t == "NPCReply" for t, _ in ASKED), ASKED)
check("...the promise field is not asked of a line that said nothing", ASKED and not any("they_promised" in p for _, p in ASKED), ASKED)
check("...no told row from the model's remember, no name row", c["told"] == [], c)
check("...no promise heard", c["promise"] == [], c)
check("...no name given: knows_as is not set", not c["knows_as"], c)
check("...the bystander overhears no name: no heard row, no heard_of", by["heard"] == [] and not by["heard_of"], by)
check("...the meeting and the hour of the talk stand as before", seen.met and seen.last_talk_at > 0, (seen.met, seen.last_talk_at))
TRUST_STAGE = seen.trust
check("...and the person's own record of the talk keeps the line they answered", any(STAGE in h for h in store.load_npc("u1").heard), store.load_npc("u1").heard)

# ---- 2. deed and words: the words' claims are kept; a name only in the deed is not
gather("u3", "u2")
talk("u3", '*I tap the scar on my wrist where the name Sefa is inked* "I will mend your fence before the rains, you have my word."',
     extra=dict(CLAIMS, they_promised="to mend the fence before the rains"))
c = claims_of("u3")
check("2. deed and words: what the words gave is a told row", any("debt" in t for t in c["told"]), c)
check("...the promise said aloud is heard", any("fence" in t for t in c["promise"]), c)
check("...a name that is only in the deed is not a name given", not c["knows_as"] and not any("Sefa" in t for t in c["told"]), c)
check("...nor overheard by the one standing by", not claims_of("u2")["heard"], claims_of("u2"))
gather("u4", "u2")
talk("u4", '*I set my pack down* "They call me Sefa, and I will see your cart mended."', extra=dict(CLAIMS, they_promised="to see the cart mended"))
c = claims_of("u4")
check("...a name said in the words is kept, and overheard", c["knows_as"] == "Sefa" and any("Sefa" in t for t in claims_of("u2")["heard"]),
      (c, claims_of("u2")))

# ---- 3. plain indirect speech is something said (the control)
gather("u5", "u6")
talk("u5", "I tell Deme my name is Sefa and promise I will pay back the debt by the full moon")
c = claims_of("u5")
check("...trust moves as it does for a line that said something", regard.of(store.load_npc("u5"), ws.acting).trust == TRUST_STAGE,
      (regard.of(store.load_npc("u5"), ws.acting).trust, TRUST_STAGE))
check("3. indirect speech: told row, promise heard, the name given and overheard, as before",
      any("debt" in t for t in c["told"]) and c["promise"] and c["knows_as"] == "Sefa" and claims_of("u6")["heard"], (c, claims_of("u6")))

# ---- 4. the decide-then-speak path: the same guard, through the decision's answer
reply_rules.R["decide_then_speak"] = True
gather("u6", "u5")
talk("u6", "*I lean across the table and tell Pell my name is Sefa, and that I will settle the rest by dusk*")
c = claims_of("u6")
check("4. decided, then spoken, all deed: the person answers", any(t == "NPCSpeech" for t, _ in ASKED), ASKED)
check("...and nothing is claimed: no told, no promise, no name", not c["told"] and not c["promise"] and not c["knows_as"], c)
store.save_npc(NPC(id="u7", name="Arno Pike", people="human", role="farmer", location=PLACE))
gather("u7", "u5")
talk("u7", "I tell Arno my name is Sefa and that I will return with the rest by dusk")
check("...the same path keeps what indirect speech said", claims_of("u7")["knows_as"] == "Sefa" and claims_of("u7")["told"], claims_of("u7"))
reply_rules.R["decide_then_speak"] = False

# ---- 5. a hire
H = {"id": "h1", "name": "Wil Garrow", "role": "fighter", "level": 3, "permanent": True, "temper": ["blunt"], "blurb": "a quiet sellsword", "active": True}
H2 = {"id": "h2", "name": "Mara Quell", "role": "healer", "level": 3, "permanent": True, "temper": ["gentle"], "blurb": "a field healer", "active": True}
ws.player.party = [dict(H), dict(H2)]
ws.player.party_mode = "with"
store.save_player(ws.player)
SAYS = iter(["Hm. Noted.", "Fair enough, then.", "I will hold you to that.", "If you say so.", "We will see about that.", "Right you are."] * 3)
stub.companion = lambda u: {"speech": next(SAYS), "gesture": "", "remember": "The one who hired me carries an old debt.",   # never twice alike
                            "impression": "", "they_promised": "a full share of the next purse"}


def hire_facts(i=0):
    return [m.get("text", "") for m in ws.player.party[i].get("memories", [])]


gather()
HSTAGE = "*I clap Wil on the shoulder and promise him a full share, my name is Sefa*"
talk("hire:h1", HSTAGE)
check("5. a hire, all deed: they answer", any(t == "CompanionReply" for t, _ in ASKED), ASKED)
check("...and keep no fact and no promise from it", not any("debt" in t or "share" in t for t in hire_facts()), hire_facts())
check("...while the one beside them still has the line in what they heard", any(HSTAGE[:30] in s for _, s in ws.player.party[1].get("talk", [])),
      ws.player.party[1].get("talk", [])[-2:])
ws.player.party[0]["memories"] = []
gather()
talk("hire:h1", '*I glance at Wil* "You will get a full share, I swear it."')
check("...deed and words: the words' fact and promise are kept", any("share" in t for t in hire_facts()) and any("debt" in t for t in hire_facts()),
      hire_facts())
ws.player.party[0]["memories"] = []
gather()
talk("hire:h1", "I tell Wil he will get a full share of the next purse")
check("...indirect speech: kept, as before", any("share" in t for t in hire_facts()), hire_facts())
ws.player.party[0]["memories"] = []
ASKED.clear()                                                  # their name alone, in asterisks: the hire's intercept takes it (hire_turn)
stub.plan = [{"kind": "look"}]
ws.turn("*Wil*")
check("...a hire's intercept, all deed: answered, nothing kept",
      any(t == "CompanionReply" for t, _ in ASKED) and not any("debt" in t or "share" in t for t in hire_facts()),
      (ASKED, hire_facts(), ws.__dict__.get("_hire_last"), store.meta.turn))
ws.player.party = []
ws.__dict__.pop("_hire_last", None)
store.save_player(ws.player)
del stub.companion

# ---- 6. the scene's own readers of the words: a prisoner's deal, Orenna's name
gather("u5")
ws.player.prisoners["u5"] = {"deal": False, "arc": None, "node": None, "tip": "", "asked": 0, "day": 0, "escort": True}
talk("u5", "*I make it plain with my eyes that I will let you go*", extra={})
check("6. a prisoner's deal is not struck from a look", ws.player.prisoners["u5"]["deal"] is False, ws.player.prisoners["u5"])
gather("u5")
talk("u5", '*I crouch down* "Talk, and I will let you go."', extra={})
check("...and is from the words", ws.player.prisoners["u5"]["deal"] is True, ws.player.prisoners["u5"])
ws.player.prisoners.pop("u5", None)
ws.player.character.level = max(ws.player.character.level, orenna.O["gate"]["level"])
ws.player.orenna = {}
gather("u6")
talk("u6", "*I trace the name Orenna in the spilled ale and watch her face*", extra={})
check("...Orenna's quest does not start from a name in a deed", not orenna.stage(ws.player), ws.player.orenna)
gather("u6")
talk("u6", '*I lean closer* "Have you ever heard the name Orenna?"', extra={})
check("...and does from the name said", orenna.stage(ws.player) == "named", ws.player.orenna)
ws.player.orenna = {}

# ---- 6b. a situation's way: a clue told in a deed leaves no told mark; the trusted mark and the "heard" deed follow any talk alike
from engine import events, pulse
store.save_npc(NPC(id="u11", name="Orla Penn", people="human", role="farmer", location=PLACE))
store.save_npc(NPC(id="u12", name="Gant Rusk", people="human", role="farmer", location=PLACE))
st = store.load_world_state() or pulse.empty_state(ws.minutes)
st.setdefault("threads", []).append({
    "id": "thu825", "title": "The broken cart", "tier": "rare", "place": PLACE, "times": [ws.minutes, ws.minutes + 6 * 1440], "status": "active",
    "made": ws.minutes, "stage": 0, "stages": [{"description": "Trouble.", "effects": []}], "kind": "trouble", "groups": ["everyone"],
    "fallout": {"description": "", "effects": []}, "resolution": "", "triumph": None, "parts": [],
    "clues": [{"label": "a cracked wagon wheel", "found": True, "npc": "u12", "points_to": PLACE}],
    "paths": [{"kind": "part", "target": "u11", "need": "told", "done": False},
              {"kind": "part", "target": "u11", "need": "trusted", "done": False}]})
with ws.operation("test", "a situation that has begun"):
    store.save_world_state(st)
store.meta.minutes += 1
DEEDS: list = []
_after = events.after_deed
events.after_deed = lambda w, d: DEEDS.append(d)               # the deed noted, its consequences not run: what is pinned is that it comes


def ways():
    th = next(x for x in store.load_world_state()["threads"] if x["id"] == "thu825")
    return {p["need"]: p for p in th["paths"]}


gather("u11")
talk("u11", "*I set the cracked wagon wheel I found down at Orla's feet and point to where it broke*", extra={})
w = ways()
check("6b. a clue shown in a deed is no clue told: no told mark on the way", not w["told"].get("told"), w["told"])
check("...the trusted way is not met, and its first word's trust is kept, as for any talk",
      not w["trusted"].get("trusted") and ws.acting in (w["trusted"].get("trust_from") or {}), w["trusted"])
check("...and the situation hears of the talk all the same (the heard deed)", [d["kind"] for d in DEEDS] == ["heard"] and DEEDS[0]["npc"] == "u11", DEEDS)
from_first = dict(w["trusted"].get("trust_from") or {})
gather("u11")
talk("u11", '*I set it down* "I found a cracked wagon wheel by the stable, split clean through."', extra={})
w = ways()
check("...told in words, the told mark is the character's", w["told"].get("told") == ws.acting, w["told"])
check("...the trusted way as before: not met, its first word's trust unchanged", not w["trusted"].get("trusted")
      and (w["trusted"].get("trust_from") or {}) == from_first, (w["trusted"], from_first))
check("...and the heard deed again, one a talk", [d["kind"] for d in DEEDS] == ["heard", "heard"], DEEDS)
events.after_deed = _after

# ---- 7. a forced talk: with the key on, nothing said is no conversation; with it off, the ordinary path keeps no claim
law.L["assault"]["needs_effect"] = True
store.save_npc(NPC(id="u8", name="Bryn Holloway", people="human", role="farmer", location=PLACE))
gather("u8", "u2")
talk("u8", "*I grab Bryn by the collar; my name is Sefa and I will be back*", force=True)
check("7. key on, a forced talk with nothing said: nobody is asked to answer", not any(t in ("NPCReply", "NPCSpeech") for t, _ in ASKED), ASKED)
check("...and nothing is claimed", not claims_of("u8")["told"] and not claims_of("u8")["knows_as"] and not claims_of("u8")["promise"], claims_of("u8"))
law.L["assault"]["needs_effect"] = False
store.save_npc(NPC(id="u9", name="Lio Marsh", people="human", role="farmer", location=PLACE))
store.save_npc(NPC(id="u10", name="Wenda Crale", people="human", role="farmer", location=PLACE))
gather("u9", "u10")
talk("u9", "*I grab Lio by the collar; my name is Sefa and I will be back*", force=True)
c = claims_of("u9")
check("...key off, the ordinary path: the person answers", any(t == "NPCReply" for t, _ in ASKED), ASKED)
check("...and nothing is claimed: no told, no promise, no name, nothing overheard", not c["told"] and not c["promise"] and not c["knows_as"]
      and not claims_of("u10")["heard"] and not claims_of("u10")["heard_of"], (c, claims_of("u10")))
law.L["assault"]["needs_effect"] = True

# ---- 7b. a word to a hire in a fight
from types import SimpleNamespace as NS
from engine import combat
from scenes.combat_scene import CombatScene
CHOICE = [{"kind": "talk", "target": ""}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))
ws.player.party = [dict(H, memories=[])]
ws.player.party_mode = "with"
store.save_player(ws.player)
SAYS = iter(["Not now.", "Later, then.", "Eyes front.", "Heard you.", "Mind the left."] * 3)
stub.companion = lambda u: {"speech": next(SAYS), "gesture": "", "remember": "The one who hired me carries an old debt.",
                            "impression": "", "they_promised": "a full share of the next purse"}
gather()
wolf = ws.world.bestiary["wolf"]
ws.combat = CombatScene.begin(ws, wolf, [combat.fighter_from_creature(wolf, 1, "normal", "e0", name="wolf 1")], "Out of the hedge,")
rnd = ws.combat.fight.round
ASKED.clear()
ws.turn("*a slow nod for Wil, and a promise of a full share*")
check("7b. in a fight, a hire given a deed alone answers, free of a turn", any(t == "CompanionReply" for t, _ in ASKED)
      and ws.combat is not None and ws.combat.fight.round == rnd, (ASKED, ws.combat and ws.combat.fight.round, rnd))
check("...and keeps no fact and no promise from it", not any("debt" in t or "share" in t for t in hire_facts()), hire_facts())
ASKED.clear()
ws.turn('Wil, "you get a full share of the purse, I swear it."')
check("...with words said, they keep both", any(t == "CompanionReply" for t, _ in ASKED)
      and any("share" in t for t in hire_facts()) and any("debt" in t for t in hire_facts()), (ASKED, hire_facts()))
ws.combat = None
store.clear_combat() if hasattr(store, "clear_combat") else None
ws.player.party = []
store.save_player(ws.player)
del stub.companion
game.close()

# ---- 8. Maren: a line that said nothing is never "They told me"
g2 = simlib.campaign("unsaid_825_maren", seed=826, location=PLACE, minutes=700, never_mentor=False)
w2, s2 = g2.scene, g2.store
w2.enter(PLACE)
w2.player.mentor.pop("never", None)
mentor.set_stage(w2.player, "harvest")
w2.mentor_tick = lambda *a, **k: None
w2.present = []
s2.save_player(w2.player)


def maren(text, speech="", **step):
    ASKED.clear()
    stub.plan = [{"kind": "talk", "target": "", "speech": speech, **step}]
    w2.turn(text)
    stub.plan = None


def told_maren():
    return [m.text for m in mentor.make_npc(w2.player, w2.minutes, 1, PLACE).memories if m.text.startswith("They told me")]


MSTAGE = "*I sit on a stump, rub my sore shoulder, and tell her my name is Sefa*"
maren(MSTAGE)
check("8. Maren, all deed: she answers", any(t == "MentorReply" for t, _ in ASKED), ASKED)
check("...and it is never what they told her", not any("stump" in t for t in told_maren()), told_maren())
check("...nor among what the player has said to her", not any(w == "Player" and "stump" in t for w, t in w2.player.mentor.get("chat", [])),
      w2.player.mentor.get("chat", [])[-3:])
check("...while her talk keeps the line she answered", any("stump" in t for _, t in w2.player.mentor.get("chat", [])), w2.player.mentor.get("chat", [])[-3:])
maren('*I wipe the blade clean* "Where did you learn to swing like that?"')
check("...deed and words: the words are what they told her", any("Where did you learn" in t for t in told_maren()), told_maren())
maren("I tell Maren I grew up on a farm past the river")
check("...indirect speech: told, as before", any("farm past the river" in t for t in told_maren()), told_maren())
w2.player.mentor["chat"] = []
ASKED.clear()
from engine import turnlog
ROWS = []
_record = turnlog.record
turnlog.record = lambda turn, text, by, **f: (ROWS.append((text, by, f.get("final"))), _record(turn, text, by, **f))[1]
WAVE = "*Maren gets a wave from me while I check the snares?*"
maren(WAVE)
turnlog.record = _record
row = next((r for r in reversed(ROWS) if r[0] == WAVE), None)
check("...her name in a line of deed (f840: named, not called): the reader takes it, not her intercept, and its talk with no words is "
      "read as the gesture it is (gesture_only), so nothing is said to her and nothing is what they told her",
      row is not None and row[1] == "interpret" and [x.get("kind") for x in row[2] or []] == ["other"]
      and not any(t == "MentorReply" for t, _ in ASKED) and not any("snares" in t for t in told_maren()), (row, ASKED, told_maren()))
maren("*Maren gets a wave from me while I check the snares* Anything out here?", speech="Anything out here?")
check("...and with words in it, read as talk: answered, and the deed is never what they told her",
      any(t == "MentorReply" for t, _ in ASKED) and not any("snares" in t for t in told_maren()), (ASKED, told_maren()))

# ---- 8b. an answer to one of her own questions
w2.player.mentor["chat"] = []
with w2.operation("test", "her question"):
    w2.mentor_ask("first", "What brings you to Parth?")
ANSWER = "*I shrug and look past her at the road, saying nothing about it*"
w2.turn(ANSWER)
chat_rows = w2.player.mentor.get("chat", [])
check("8b. an answer to her question that is all deed is kept in her talk under the deed's label",
      [getattr(mentor, "DEED", "Player (no words)"), ANSWER] in [list(r) for r in chat_rows], chat_rows[-3:])   # read so, the parent fails here, not on a name
check("...and is not among what they told her, nor in her fact sheet's things they have told her",
      not any("shrug" in t for t in told_maren()) and "shrug" not in mentor.facts(w2.player, PLACE), (told_maren(), chat_rows[-3:]))
w2.player.mentor["chat"] = []
with w2.operation("test", "her question again"):
    w2.mentor_ask("first", "What brings you to Parth?")
SPOKEN = '"I came south looking for honest work with the guild."'
w2.turn(SPOKEN)
check("...a spoken answer is what they told her, and in her fact sheet", any("honest work" in t for t in told_maren())
      and "honest work" in mentor.facts(w2.player, PLACE), (told_maren(), w2.player.mentor.get("chat", [])[-3:]))

# ---- 8c. a word to Maren in a fight
w2.player.mentor["chat"] = []
with w2.operation("test", "her next question let go"):        # the spoken answer drew her next question; the fight's lines are not its answer
    w2.store.clear_question()
CHOICE[0] = {"kind": "talk", "target": ""}
wolf = w2.world.bestiary["wolf"]
w2.combat = CombatScene.begin(w2, wolf, [combat.fighter_from_creature(wolf, 1, "normal", "e0", name="wolf 1")], "Out of the hedge,")
w2.combat.fight.mentor = True                                  # her fight, as the hunt's is (scenes/mentor_actions.py mentor_wolves)
with w2.operation("test", "her fight"):
    w2.store.save_combat(w2.combat.to_json())
ASKED.clear()
w2.turn("*a tired nod toward Maren while I keep my guard up and my name, Sefa, to myself*")
check("8c. in a fight, Maren given a deed alone answers", any(t == "MentorReply" for t, _ in ASKED), ASKED)
check("...and it is never what they told her", not any(w == "Player" for w, _ in w2.player.mentor.get("chat", []))
      and not any("tired nod" in t for t in told_maren()), w2.player.mentor.get("chat", [])[-3:])
ASKED.clear()
w2.turn('"Maren, which one do I take first?"')
check("...with words said, it is", any(t == "MentorReply" for t, _ in ASKED) and any("which one do I take" in t for t in told_maren()),
      (ASKED, w2.player.mentor.get("chat", [])[-3:]))
w2.combat = None
g2.close()

# ---- 9. an audience asked for in a deed opens no door
from engine import court
g3 = simlib.campaign("unsaid_825_court", seed=827, location="lethoria", minutes=120)
w3, s3 = g3.scene, g3.store
w3.enter("lethoria")
w3.enter("lethoria_palace")
keeper = next(n for n in w3.residents if n.role == "chamberlain")
w3.player.reputation["lethoria"] = 30                          # a name the town knows: asked, the door opens


def ask_keeper(text):
    ASKED.clear(); ASKED_TEXT.clear()
    stub.plan = [{"kind": "talk", "target": keeper.id, "speech": ""}]
    w3.turn(text)
    stub.plan = None
    return " ".join(ASKED_TEXT)


said = ask_keeper("*I bow low to the chamberlain and gesture at the doors of the throne room, asking to see the queen*")
check("9. an audience asked for in a deed: the keeper answers, the door's own line in what they are told", ASKED and "YOU KEEP THE DOOR" in said, said[-400:])
check("...and nothing is granted: no audience kept, no answer of a grant told them", not court.admitted(w3, "lethoria_palace")
      and "lethoria_palace" not in w3.player.audiences and "THE ANSWER IS YES" not in said, (w3.player.audiences, said[-300:]))
w3.end_conversation()
said = ask_keeper('"I would like an audience with the queen."')
check("...asked in words, it is granted, and they are told so", court.admitted(w3, "lethoria_palace") and "THE ANSWER IS YES" in said,
      (w3.player.audiences, said[-300:]))
g3.close()
spy()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
