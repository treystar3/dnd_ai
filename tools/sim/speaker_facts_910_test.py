"""(f910) A speaker owed something is told it, and is told what did not happen (docs/design/84 A1; the owner's D2 of 2026-12-10).
The class is a townsperson answering or remarking (scenes/world.py talk_request) and a companion answering (scenes/party_actions.py
hire_talk). One function (engine/owed.py lines), keyed by the character's id and the listener, hands them each key item that
character holds meant for them (the delivery's own test, meant_for); each job of that character's they settle (the guild's clerk a
guild job, the one who asked any other, the one a delivery goes to), not finished, or done and not yet handed in; and what this turn
did not do between that character and them (computed from the turn's rows and what the step could have written, as docs/design/40
part 3 has it for the narrator): each line said only to one who could be its row's other party, and left out when a row of this turn
says it happened; none in a turn a fight is on or ran. Every give that stands writes a `given` row, a key item's delivery among them,
which the one it was given to reads as decided. The words are data (data/rules/reply.yaml owed), checked at startup. Held, each
unlike the watch captain's dispatch that found it:
1. a herbalist's delivery carried to a priest (the job's to_id), spoken to before it is handed over: the priest is told it is carried
   for her and not handed over, that the job is not finished, that the one speaking has handed her nothing and finished no job with
   her, and that she has not treated them; never among what she knows; the farmer standing by is told only that nothing was handed
   to him (he settles no job and heals no one); the herbalist who asked for it is told the job is not finished beside
   stakes.talk_lines' own line, and nothing of treating; a decided reply's decision and speech both carry the lines;
2. on the turn it is handed over, through the give step: the turn's record holds a given row (of, to, item, a count); her request
   holds its words under what the game has decided, not "handed you nothing", and no carried line; the job is told done and not yet
   handed in; a remark she makes in that turn is told the same; then a plain gift to the farmer: one given row, its words decided
   in his request, and not "handed you nothing";
3. the guild's clerk: an unfinished hunt is told not finished; a finished one done and not yet handed in; nothing of treating;
   handed in through the talk while another hunt is still held: not told that no job was finished with them, nor that nothing was
   handed, and the other hunt still not finished;
4. companions: a priest asked something is told nothing was handed to her and that she has not treated the one speaking, nothing of
   jobs, and "nothing presses" still stands; a fighter is told only of the handing; after the priest's real treatment this turn, not
   that she has not treated them; a second priest asked in that turn still is;
5. doc 45 rule 8 (simlib.stood_beside): a second character carrying a note meant for the farmer and holding a job that comes to him:
   the farmer's request for the second holds both; for the scene's own character neither; no record changed; a remark to a character
   the scene holds no record for is asked, with nothing owed;
6. none of it reaches the page, the character's knowledge, a townsperson's memory or a companion's;
7. while a fight is on, or over and not yet left, or ended earlier in the turn (through the turn: a remark after a fight won that
   turn), no line of what the turn did not do; in the next turn, again;
8. the startup check refuses a missing line, a dash, an unknown place, a line that would read as forced, a row the turn's record does
   not declare or a coin's reason does not write, and a line said to no one it knows.
Run: python tools/sim/speaker_facts_910_test.py"""
import copy
import random
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 910)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from ui import console                                                                               # noqa: E402
SAID = []
console.put("say", lambda t, s="": SAID.append((s, str(t))))
console.put("npc_says", lambda s, t, g="": SAID.append((s, str(t))))
console.put("dialogue", lambda b, s, t, a: SAID.append((s, str(t))))
console.put("status_block", lambda *a, **k: None)
console.put("combat_state", lambda *a, **k: False)
console.put("combat_panel", lambda lines: None)
from core.models import KeyItem                                                                      # noqa: E402
from engine import inventory as inv, ledger, pools, regard, routines                                 # noqa: E402
from engine import reply as reply_rules                                                              # noqa: E402
from npc.models import NPC                                                                           # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


CARRIED = "The one you are speaking with carries something meant for you: {item}. It has not been handed to you."
OPEN = "The one you are speaking with has taken on a job: {title}. It is not finished."
READY = "The one you are speaking with has taken on a job: {title}. The work is done, and it has not been handed in yet."
DELIVERED = "The player handed {name} the thing meant for them: {item}."
HANDED = "The one you are speaking with has handed you nothing this turn."
FINISHED = "The one you are speaking with has finished no job with you this turn."
TREATED = "You have not treated the one you are speaking with this turn."
WORDS = ("carries something meant for you", "has taken on a job:", "has handed you nothing", "has finished no job", "You have not treated",
         "the thing meant for them")
DECIDED_HEAD = "WHAT THE GAME HAS DECIDED THIS TURN"
TALKS = ("NPCReply", "NPCSpeech", "NPCDecision", "NPCRemark")
ASKED = []                                                   # (title, the request's user text)
real = simlib.below()


def chat(**k):
    ASKED.append((k["format"].get("title"), "\n".join(str(m.get("content", "")) for m in k["messages"] if m.get("role") == "user")))
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat)
routines.away = lambda *a, **k: False                        # who is here is the test's to say
stub.a_CustodyReading = lambda u, k: {"matches": True, "prior_hearing_claims": []}    # a companion's answer agrees with the page


def asked(n, *titles):
    return [u for t, u in ASKED[n:] if t in titles]


def also_knows(req: str) -> str:
    return req.split("RIGHT NOW YOU ALSO KNOW:", 1)[1] if "RIGHT NOW YOU ALSO KNOW:" in req else ""


def what_you_know(req: str) -> str:
    return req.split("WHAT YOU KNOW:", 1)[1].split("RIGHT NOW YOU ALSO KNOW", 1)[0] if "WHAT YOU KNOW:" in req else ""


def say(w, text, target, plan=None):
    """One typed line through the game's own loop, the reader stubbed to `plan` (a talk to `target` by default)."""
    n = len(ASKED)
    stub.plan = plan or [{"kind": "talk", "target": target, "speech": text}]
    try:
        w.play(text)
    finally:
        stub.plan = None
    return n


def person(w, nid, name, role):
    p = NPC(id=nid, name=name, people="human", role=role, location=w.player.location, traits=[], trust=50)
    regard.own(p, w.acting).name_known = True
    w.store.save_npc(p)
    return p


def job(qid, title, **fields):
    return {"id": qid, "kind": "deliver", "title": title, "letter": "F", "guild": False, "issuer": "", "issuer_name": "", "count": 1,
            "progress": 0, "coins": 375, "xp": 155, "posted": 0, **fields}


def hunt(qid, title, count, progress):
    return {"id": qid, "kind": "hunt", "title": title, "letter": "F", "guild": True, "issuer": "guild", "issuer_name": "the guild",
            "count": count, "progress": progress, "coins": 750, "xp": 310, "posted": 0, "place": "greywood", "creature": "wolf",
            "hall": "guild_house"}


def first(reqs):
    return reqs[0] if reqs else ""


# ---- 1. a herbalist's delivery carried to a priest, spoken to before it is handed over
g = simlib.campaign("speaker_facts_910", cls="warrior", seed=910, location="parth", minutes=2040)
w, store = g.scene, g.store
w.enter("parth")
tam, ilsa = person(w, "tam910", "Tam Reed", "herbalist"), person(w, "ilsa910", "Ilsa Venn", "priest")
farmer = person(w, "hob910", "Hob Pell", "farmer")
w.present, w.residents = [tam, ilsa, farmer], [tam, ilsa, farmer]
w.refresh_present = lambda assign=True: None                 # who is here stays as staged
TITLE = "Deliver a pouch of feverfew to Ilsa Venn"
rec = w.player_of(w.acting)
JOB = job("q910", TITLE, issuer=tam.id, issuer_name=tam.name, item="a pouch of feverfew", to_name=ilsa.name, to_role="priest", to_id=ilsa.id,
          item_description="A pouch of dried feverfew, from Tam Reed.")
POUCH = KeyItem(id="quest_q910", name="a pouch of feverfew", description="A pouch of dried feverfew, from Tam Reed.", kind="quest",
                source=tam.name, day=1, for_whom="priest")
rec.quests.append(JOB)
rec.character.key_items.append(POUCH)
store.save_player(rec)

n = say(w, "Good day, Mother. How are the sick keeping?", ilsa.id)
req = first(asked(n, *TALKS))
know = also_knows(req)
check("1. before it is handed over, the priest is told it is carried for her and not handed to her",
      CARRIED.format(item=POUCH.name) in know, know[:900] or [a[0] for a in ASKED[n:]])
check("...that the job that brings it is not finished", OPEN.format(title=TITLE) in know, know[:900])
check("...that the one speaking has handed her nothing and finished no job with her, and that she has not treated them (a priest heals)",
      HANDED in know and FINISHED in know and TREATED in know, know[:900])
check("...each among the lines about the moment, never among what she knows (no reply can name it as revealed)",
      not any(x in what_you_know(req) for x in WORDS))

n = say(w, "Fine weather for the fields.", farmer.id)
req = first(asked(n, *TALKS))
check("...the farmer standing by: no carried line and no job line", req and not any(x in req for x in WORDS[:2]) and TITLE not in req,
      also_knows(req)[:600])
check("...told that he was handed nothing, and nothing of jobs or treating (he settles none, and heals no one)",
      HANDED in also_knows(req) and FINISHED not in req and TREATED not in req, also_knows(req)[:600])

n = say(w, "Tam, any word from the hills?", tam.id)
req = first(asked(n, *TALKS))
check("...the herbalist who asked for it, and pays for it: the job told not finished, beside stakes.talk_lines' own line; no carried line",
      req and OPEN.format(title=TITLE) in also_knows(req) and f"YOU ASKED THE GUILD TO POST A JOB: {TITLE}" in req
      and "carries something meant for you" not in req and READY.format(title=TITLE) not in req, also_knows(req)[:900])
check("...told no job was finished with him, and nothing of treating (a herbalist's role has no heal)", FINISHED in req and TREATED not in req,
      also_knows(req)[:900])

reply_rules.R["decide_then_speak"] = True
n = say(w, "Is there anything I can carry for you, Mother?", ilsa.id)
reply_rules.R["decide_then_speak"] = False
dec, spk = first(asked(n, "NPCDecision")), first(asked(n, "NPCSpeech"))
check("1b. a decided reply: the decision's request carries the lines that bear on what she does",
      CARRIED.format(item=POUCH.name) in dec and HANDED in dec, [a[0] for a in ASKED[n:]])
check("...and the speech's request too", CARRIED.format(item=POUCH.name) in spk and HANDED in spk, [a[0] for a in ASKED[n:]])
d = getattr(w, "decision", None)
check("...never one of the things she could tell", d is None or not any(x in c.text for c in d.candidates for x in WORDS))

# ---- 2. the turn it is handed over, through the give step; a remark she makes in that turn
real_take = w.take_line


def take(text):
    out = real_take(text)
    w.remark_due(ilsa.id, "The pouch of feverfew is in her hands now.", of=w.acting)
    return out


w.take_line = take
n = say(w, "I hand Ilsa the pouch of feverfew.", ilsa.id, plan=[{"kind": "give", "target": ilsa.id, "item": "pouch of feverfew"}])
w.take_line = real_take
rec = w.player_of(w.acting)
held_job = next((q for q in rec.quests if q["id"] == "q910"), {})
check("(the pouch delivered: gone from the character, the job done)", not any(k.id == POUCH.id for k in rec.character.key_items)
      and held_job.get("progress") == 1, (rec.character.key_items, held_job))
given = [r for r in ledger.last() if r["kind"] == "given"]
check("2. the delivery writes a row of the turn's record: given, by the character, to her, the item, one of it",
      len(given) == 1 and given[0].get("of") == w.acting and given[0].get("to") == ilsa.id and given[0].get("item") == POUCH.id
      and given[0].get("count") == 1 and given[0].get("say"), ledger.last())
req = first(asked(n, "NPCReply"))
said_ = DELIVERED.format(name=ilsa.label(w.acting), item=POUCH.name)
decided = next((ln for ln in req.splitlines() if DECIDED_HEAD in ln), "")
check("...her request holds its words under what the game has decided", said_ in decided, (decided, also_knows(req)[:900]))
check("...not that she was handed nothing, and no carried line", req and HANDED not in req and "carries something meant for you" not in req,
      also_knows(req)[:900])
check("...the job told done and not yet handed in, no longer unfinished", READY.format(title=TITLE) in req and OPEN.format(title=TITLE) not in req,
      also_knows(req)[:900])
check("...what did not happen with her is still told", FINISHED in req and TREATED in req, also_knows(req)[:900])
rem = first(asked(n, "NPCRemark"))
check("...her remark in that turn is told the same", said_ in rem and HANDED not in rem and READY.format(title=TITLE) in rem
      and FINISHED in rem, also_knows(rem)[:900] or [a[0] for a in ASKED[n:]])

say(w, "Hob, a word.", farmer.id)                            # he is the one spoken with, as a gift's reading asks
w.to_pack(inv.make_good("trail_ration", 1))
stub.gift_addressee = ""
n = say(w, "I give Hob a trail ration.", farmer.id, plan=[{"kind": "give", "target": farmer.id, "item": "trail ration"}])
stub.gift_addressee = None
given = [r for r in ledger.last() if r["kind"] == "given"]
req = first(asked(n, "NPCReply"))
decided = next((ln for ln in req.splitlines() if DECIDED_HEAD in ln), "")
check("2b. a plain gift that stands writes one given row (of, to, the lot, a count), as the compound route's",
      len(given) == 1 and given[0].get("of") == w.acting and given[0].get("to") == farmer.id and given[0].get("item")
      and given[0].get("count") == 1 and given[0].get("lots"), ledger.last())
check("...his request holds its words as decided, and not that he was handed nothing",
      given and given[0]["say"] in decided and HANDED not in req, (decided, also_knows(req)[:600]))

# ---- 5. rule 8 (doc 45): a second character carrying a note meant for the farmer, with a job that comes to him
NOTE = KeyItem(id="farm_note910", name="a note for the farmer", description="A folded note.", kind="quest", source="the miller",
               for_whom=farmer.name)
FJOB = job("q910b", "Deliver the miller's note to the farmer", to_id=farmer.id, to_name=farmer.name, to_role="farmer",
           item="a note for the farmer")
second = simlib.stood_beside(w, "second")
second.character.key_items, second.quests = [NOTE], [FJOB]
w.characters = lambda: [w.player.character, second.character]      # the scene's two, as a scene holding both will
mine_before = store.load_player().model_dump_json()
try:
    x2 = " ".join(w.talk_request(farmer, "second", "Good day.", convo=[], stance="").args["extra"])
    x1 = " ".join(w.talk_request(farmer, w.acting, "Good day.", convo=[], stance="").args["extra"])
    check("5. rule 8: the farmer's request for the second holds the second's note meant for him, and the second's job",
          CARRIED.format(item=NOTE.name) in x2 and OPEN.format(title=FJOB["title"]) in x2 and FINISHED in x2, x2[-900:])
    check("...for the scene's own character, neither", NOTE.name not in x1 and FJOB["title"] not in x1 and FINISHED not in x1, x1[-900:])
    check("...and neither request changed a record", store.load_player().model_dump_json() == mine_before
          and second.character.key_items == [NOTE] and second.quests == [FJOB])
finally:
    del w.player_of
    del w.characters
_c1, c3 = simlib.two_characters(w)
w.characters = lambda: [w.player.character, c3]                    # a character the scene holds no record for (player_of refuses)
try:
    x3 = " ".join(w.talk_request(farmer, c3.id, "Good day.", convo=[], stance="", decide=False, remark=True).args["extra"])
    ok3 = HANDED in x3 and "carries something meant for you" not in x3 and "has taken on a job:" not in x3
except ValueError as e:
    ok3, x3 = False, repr(e)
finally:
    del w.characters
check("...one the scene holds no record for: their remark is asked, told what the turn did not do, and nothing owed (none to read)",
      ok3, x3[-600:])

# ---- 7. while a fight is on, or over, or ended earlier in the turn: nothing of what the turn did not do
from scenes import combat_scene as cs                                                                # noqa: E402
try:
    from engine import owed
except ImportError:
    owed = None
if owed is not None and hasattr(cs, "ended"):
    was = w.combat
    w.combat = NS(fight=NS(over=""))
    during = owed.lines(w, w.acting, ilsa)
    w.combat.fight.over = "victory"
    over = owed.lines(w, w.acting, ilsa)
    w.combat = None
    w.ran = []
    cs.ended(w)
    ended = owed.lines(w, w.acting, ilsa)
    w.ran = []
    later = owed.lines(w, w.acting, ilsa)
    w.combat = was
else:
    during = over = ended = later = []
check("7. while a fight is on, over and not yet left, or ended in this turn, no line of what the turn did not do (its acts are no rows)",
      owed is not None and not any(x in ln for ln in during + over + ended for x in (HANDED, FINISHED, TREATED))
      and READY.format(title=TITLE) in during, (during, over, ended))
check("...in a turn with no fight, told again", HANDED in later and TREATED in later, later)

# ---- 6. none of it on the page, in the character's knowledge, or in anyone's memory
shown = [str(t) for _, t in SHOWN] + [str(t) for _, t in SAID]
check("6. none of it reaches the page", not any(x in t for t in shown for x in WORDS), [t for t in shown if any(x in t for x in WORDS)])
mem = [m.text for p in (ilsa, farmer, tam) for m in store.load_npc(p.id).memories]
check("...nor the character's knowledge, nor a townsperson's memory",
      not any(x in str(k) for k in w.player_of(w.acting).character.knowledge for x in WORDS)
      and not any(x in t for t in mem for x in WORDS), [t for t in mem if any(x in t for x in WORDS)])
g.close()

# ---- 3. the guild's clerk: an unfinished hunt, a finished one, one handed in while another is held
g2 = simlib.campaign("speaker_facts_910_hall", cls="warrior", seed=910, location="guild_house", minutes=2040)
w2 = g2.scene
w2.enter("guild_house")
clerk = w2.clerk_here() or person(w2, "odo910", "Odo Marr", "guild_clerk")
w2.present = [clerk, *[n for n in w2.present if n.id != clerk.id]]
w2.refresh_present = lambda assign=True: None
clerk = w2.clerk_here()
check("(the hall has its clerk)", clerk is not None)
HUNT, BOARS = "Hunt 3 wolves in the Greywood", "Hunt 2 boars in the Greywood"
rec2 = w2.player_of(w2.acting)
rec2.quests += [hunt("h910", HUNT, 3, 1), hunt("h910b", BOARS, 2, 0)]
g2.store.save_player(rec2)
n = say(w2, "Anything new on the board today?", clerk.id)
req = first(asked(n, *TALKS))
check("3. the clerk, the character holding unfinished hunts: each told not finished", OPEN.format(title=HUNT) in also_knows(req)
      and OPEN.format(title=BOARS) in also_knows(req) and READY.format(title=HUNT) not in req, also_knows(req)[:900] or [a[0] for a in ASKED[n:]])
check("...that no job was finished with them this turn, and nothing of treating (a clerk heals no one)",
      FINISHED in also_knows(req) and TREATED not in req, also_knows(req)[:900])
next(q for q in w2.player_of(w2.acting).quests if q["id"] == "h910")["progress"] = 3
x = " ".join(w2.talk_request(clerk, w2.acting, "Anything new?", convo=[], stance="").args["extra"])
check("...the hunt finished and not handed in: told the work is done and not yet handed in", READY.format(title=HUNT) in x
      and OPEN.format(title=HUNT) not in x, x[-900:])
n = say(w2, "I am here to hand in the wolf hunt.", clerk.id)
req = first(asked(n, *TALKS))
paid = [r for r in ledger.last() if r["kind"] == "received" and r.get("why") == "reward" and r.get("by") == clerk.id]
check("...handed in through the talk (paid, the job gone) while the boar hunt is held: not told that no job was finished with them, "
      "nor that nothing was handed; the boars still not finished", paid and not any(q["id"] == "h910" for q in w2.player_of(w2.acting).quests)
      and req and FINISHED not in req and HANDED not in req and READY.format(title=HUNT) not in req and OPEN.format(title=BOARS) in req,
      (paid, also_knows(req)[:900]))
g2.close()

# ---- 7b. through the turn: a fight won in a turn, and a remark said at its end
from engine import battlefield_builder as bb, combat                                                 # noqa: E402
from services.fight import FightSpec                                                                 # noqa: E402
g4 = simlib.campaign("speaker_facts_910_fight", cls="warrior", seed=910, location="guild_house", minutes=2040)
w4 = g4.scene
w4.enter("guild_house")
wolf = w4.world.bestiary["wolf"]
foe = combat.fighter_from_creature(wolf, 1, "normal", "e1", "wolf 1", "near")
foe.hp = 1
fight, _ = cs.service_of(w4, random.Random(7)).begin(FightSpec(creature=wolf, enemies=[foe], battlefield=bb.duel_ground(), place="the test ground"))
w4.combat = cs.CombatScene(w4, fight, wolf.name)
w4.combat.show()
w4.store.save_combat(w4.combat.to_json())
bran = person(w4, "bran910", "Bran Oake", "priest")
w4.present, w4.residents = [bran], [bran]
w4.refresh_present = lambda assign=True: None
stub.bot = NS(combat_choice=lambda: {"kind": "attack", "target": "e1"})
stub.a_Narration = lambda u, k: {"text": "The fight goes on."}
take4 = w4.take_line


def take_fought(text):
    out = take4(text)
    w4.remark_due(bran.id, "The wolf is down.", of=w4.acting)
    return out


w4.take_line = take_fought
rem = ""
for _ in range(8):
    n = len(ASKED)
    w4.turn("I cut at wolf 1")
    if w4.combat is None:
        rem = first(asked(n, "NPCRemark"))
        break
w4.take_line = take4
check("7b. a fight won in a turn (no fight left on the scene): a remark said at its end is told nothing of what the turn did not do",
      w4.combat is None and rem and HANDED not in rem and TREATED not in rem, (w4.combat is None, also_knows(rem)[-600:], [a[0] for a in ASKED[n:]]))
n = say(w4, "Are you hurt, Father?", bran.id)
req = first(asked(n, *TALKS))
check("...in the next turn, with no fight, told again", HANDED in req and TREATED in req, also_knows(req)[-600:])
g4.close()

# ---- 4. companions
g3 = simlib.campaign("speaker_facts_910_party", cls="warrior", seed=8, location="tilted_plough", minutes=600)
w3 = g3.scene
w3.enter("tilted_plough")
p3 = w3.player_of(w3.acting)
mara = dict(id="h910a", name="Mara Quill", role="priest", level=4, permanent=True, active=True, pronoun="she")
tobe = dict(id="h910b", name="Tobe Ash", role="fighter", level=4, permanent=True, active=True, pronoun="he")
ansel = dict(id="h910c", name="Ansel Rook", role="priest", level=4, permanent=True, active=True, pronoun="he")
p3.party = [mara, tobe, ansel]
p3.party_mode = "with"
g3.store.save_player(p3)
top = pools.maximum(p3.character, "health")


def hire(words):
    n = len(ASKED)
    w3.hire_turn(words)
    return first(asked(n, "CompanionReply"))


def right_now(req):
    return req.split("RIGHT NOW", 1)[-1][:700]


ledger.begin()
p3.character.health = float(top)
got = hire("Mara, how was the road?")
check("4. a priest companion asked something: told nothing was handed to her and that she has not treated the one speaking",
      got and HANDED in got and TREATED in got, right_now(got))
check("...nothing of jobs (a companion settles none), and with nothing pressing, 'nothing presses' still stands",
      FINISHED not in got and "nothing presses" in got, right_now(got))
got = hire("Tobe, how was the road?")
check("...a fighter: told only of the handing (his role has no heal)", got and HANDED in got and TREATED not in got and FINISHED not in got,
      right_now(got))
ledger.begin()
p3.character.health = float(top / 2)
mara.pop("tended_at", None)
got = hire("Mara, can you heal me?")
check("...after a real treatment of hers this turn: not that she has not treated them", got and mara.get("tended_at") is not None
      and TREATED not in got and HANDED in got, right_now(got))
got = hire("Ansel, how was the road?")
check("...a second priest asked in that turn still has not", got and TREATED in got, right_now(got))
kept = [str(x) for m in w3.player_of(w3.acting).party for x in (m.get("memories") or []) + (m.get("said") or []) + (m.get("talk") or [])]
check("6. ...nor a companion's memory or what they said", not any(x in t for t in kept for x in WORDS), [t for t in kept if any(x in t for x in WORDS)])
ledger.begin()
g3.close()

# ---- 8. the startup check
good = copy.deepcopy(reply_rules.R)
check("8. the data as shipped passes", not reply_rules.problems(good) and isinstance(good.get("owed"), dict), reply_rules.problems(good))
for what, edit in (("a missing line", lambda d: d["owed"].pop("carried")),
                   ("a dash in a line", lambda d: d["owed"].__setitem__("open", "A job " + chr(0x2014) + " {title}.")),
                   ("an unknown place in a line", lambda d: d["owed"].__setitem__("ready", "Done: {job}.")),
                   ("a line that would read as forced", lambda d: d["owed"]["not_done"]["handed"].__setitem__("says", "[THE GAME HAS DECIDED: nothing.]")),
                   ("a missing line of what did not happen", lambda d: d["owed"]["not_done"].pop("treated")),
                   ("a row the turn's record does not declare", lambda d: d["owed"]["not_done"]["treated"].__setitem__("rows", ["healed"])),
                   ("a coin's reason that writes no such row", lambda d: d["owed"]["not_done"]["finished"].__setitem__("rows", ["received.bribe"])),
                   ("a line said to no one it knows", lambda d: d["owed"]["not_done"]["finished"].__setitem__("to", "everyone"))):
    d = copy.deepcopy(reply_rules.R)
    try:
        edit(d)
        got = reply_rules.problems(d)
    except Exception:                                        # the block is not there yet
        got = []
    check(f"...{what} is refused", any("owed" in p for p in got), got)

SPY()
if bad:
    print(f"\n{len(bad)} FAILED", file=sys.__stdout__)
    sys.exit(1)
print("\nall passed", file=sys.__stdout__)
