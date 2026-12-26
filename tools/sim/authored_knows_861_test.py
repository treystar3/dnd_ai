"""(f861) An authored person who is spoken to answers from what their record says they know, and she from where the lesson stands
with the one speaking (docs/design/48 row M8; the owner's decisions in doc 48 "Spoken to" and "What she is handed"). The class is a
person written in data (npc/authored.py): the rows of their block's `knows` reach the lines a reply is handed (scenes/world.py
npc_context_parts, under RIGHT NOW YOU ALSO KNOW, as plain sentences: never a fact of WHAT YOU KNOW, never a thing revealed), a row
without `about` always, a row with `about` only when the line said is about it (engine/relevance.py pick: under the stand-in no
embedder answers, so the gate falls back to shared words, and the checks on such rows prove the gate's place, not its meaning). Hers
alone is where her lesson stands with the character speaking (data/world/mentor.yaml `stands`, engine/mentor.py stands_line), read
for the `who` of the request. Held, each through the game's own talk step (a typed line, turn()) unless said:
- a person of the test's own with two rows always and one `about` row: a line to them carries the two; a line about the third's
  subject carries it as well; a line not about it does not; (f1054) something said unasked is told what its moment says bears on it, and
  none of the three, though what has happened IS about that subject;
- a person with no authored block: the request is the same byte for byte whether the list of authored blocks holds anything or not
  (and the three goldens' recorded requests replay unchanged: golden_replay_test);
- her record at the hall, a character at `met`: K1 to K4 word for word and L2, not K5, no other L line; a line asking why she helps
  newcomers carries K5; her card holds no "first contract"; no mentor_chat task, no MentorReply, no mentor_* handler in the turn log;
  a reply that says K1's content and names it in `reveals` writes no "K1" to the character's knowledge, and WHAT YOU KNOW holds no K row;
- an L line only where its words are true of the listener, else none: at `met` with the badge already on them, none; L2 only
  while she has spoken to them once (her remark, no reply since: regard's last_talk_at); `skipped`: none; `done` by walking off:
  none, after the troll (troll_done): L5; L1 only for one armed and with no rank; `harvest`, `hunt`, `board` by the function;
- her remark at the approach (f859's): (f1054) what its moment says bears on it, her late party, and no K row, no L line;
- the reader's request (the task that reads the typed line) lists her by her look with her record's id, and nowhere by her name,
  for a character not given it; by her name for one who was;
- the startup check refuses a `stands` block with a stage missing, one with a stage it does not know, and one with a dash;
- doc 45 rule 8, as it can be built (simlib.stood_beside; the request built directly, doc 45 section 2): a second character at
  `board` beside the first at `met` is handed L3 and the second's own regard, the first L2 and the first's; neither record changed by
  the other's request; then the stages swapped. (Whether the reader finds her by her look is measured on the card, not here.)
Run: python tools/sim/authored_knows_861_test.py"""
import json
import sys
from pathlib import Path
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 861)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import config                                                                              # noqa: E402
import ui.console as uc                                                                    # noqa: E402
uc.put("status_block", lambda *a, **k: None)
uc.put("combat_state", lambda *a, **k: False)
LOGS = simlib.saves_path("authored_knows_861_logs")
LOGS.mkdir(parents=True, exist_ok=True)
for key, fn in (("TURN_LOG_PATH", "turns.jsonl"), ("CRASH_LOG_PATH", "crash.log"), ("PULSE_LOG_PATH", "pulse.jsonl"),
                ("LOG_PATH", "llm_calls.jsonl"), ("SESSION_STATS_PATH", "sessions.jsonl"), ("REFUSALS_LOG_PATH", "refusals.jsonl")):
    setattr(config, key, str(LOGS / fn))
from engine import data_check, mentor, pulse, regard, routines                             # noqa: E402
from npc import authored, life, unasked                                                    # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


M = mentor.M
HALL, SQUARE = "guild_house", "trading_square"
K = {r["id"]: r["text"] for r in M["npc"]["knows"]}
L = {"": "You watch who comes into Parth. An armed stranger with no guild badge gets taken for a bandit here.",
     "met": "You have spoken to this one once. They carry no badge yet.",
     "board": "This one has joined the guild. There is a wolf hunt on the board you would start anyone on, and you mean to go along "
              "if they take it.",
     "hunt": "You are along on this one's first contract, a wolf hunt in the Greywood. It is theirs to do. You do not fight their "
             "wolves. You will not let a blow kill them.",
     "harvest": "You saw this one through their first contract."}
ASKED = []                                                   # (title, the request's user text)
real = simlib.below()


def chat(**k):
    ASKED.append((k["format"].get("title"), "\n".join(str(m.get("content", "")) for m in k["messages"] if m.get("role") == "user")))
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)                 # no embedder: relevance falls back to shared words
routines.away = lambda *a, **k: False                        # who is here is the test's to say


def asked(n, title):
    return [u for t, u in ASKED[n:] if t == title]


def last(n, title):
    got = asked(n, title)
    return got[-1] if got else ""


def also_knows(req: str) -> str:
    """The section a reply is handed its context lines under, up to the next heading."""
    if "RIGHT NOW YOU ALSO KNOW:" not in req:
        return ""
    rest = req.split("RIGHT NOW YOU ALSO KNOW:", 1)[1]
    return rest.split("YOUR MEMORIES OF THEM:", 1)[0]


def what_you_know(req: str) -> str:
    return req.split("WHAT YOU KNOW:", 1)[1].split("\n\n", 1)[0] if "WHAT YOU KNOW:" in req else ""


def turn_rows():
    p = Path(config.TURN_LOG_PATH)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def say(ws, text, target, speech=None):
    """One typed line to `target`, through turn(), the reader stubbed to a talk. The NPCReply request sent, and the turn log's rows."""
    n, r0 = len(ASKED), len(turn_rows())
    stub.plan = [{"kind": "talk", "target": target, "speech": speech or text}]
    try:
        ws.play(text)
    finally:
        stub.plan = None
    return n, turn_rows()[r0:]


def game(name, location=HALL, never=True):
    g = simlib.campaign(name, seed=861, location=location, minutes=240, never_mentor=never)
    ws = g.scene
    ws.open_world()
    simlib.notes_seen(ws)
    ws.enter(location)
    return g, ws


# ---------------------------------------------------------------- 0. the data
S = M.get("stands") or {}
check("0. her `stands` block: five stages, L1 to L5 word for word from doc 48, no `done` (it reads harvest's)",
      sorted(S) == sorted(L) and all(S.get(k) == v for k, v in L.items()), S)
check("...her card no longer says she took the stranger through their first contract", "first contract" not in M["npc"]["personality"]
      and M["npc"]["personality"].rstrip().endswith("sharply serious when someone is in real danger."), M["npc"]["personality"][-120:])
fn = getattr(data_check, "stands_problems", None)
check("...the startup check reads it, and finds nothing", fn is not None and fn() == [] and data_check.check() == [], fn and fn())
if fn is not None:
    for what, block, word in (("a stage missing", {k: v for k, v in L.items() if k != "hunt"}, "hunt"),
                              ("a stage it does not know", {**L, "done": "You saw this one through."}, "done"),
                              ("a dash", {**L, "met": "You have met this one " + chr(0x2014) + " once."}, "dash")):
        got = fn({**M, "stands": block})
        check(f"...refuses a block with {what}", any(word in p for p in got), got)
check("...the lines are instructions for the model: not listed as wording", "stands" not in Path("data/rules/wording.yaml").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- 1. a person of the test's own
OWN = {"id": "tamsin_861", "name": "Tamsin Reed", "people": "human", "role": "scout", "gender": "female", "tier": "significant",
       "epithet": "a courier in a green coat", "description": "A lean woman in a green riding coat, a satchel across her chest.",
       "protected": True, "personality": "Quick, curt and kind underneath.", "voice": "Short sentences.", "samples": ["Road's clear. Mostly."],
       "knows": [{"id": "T1", "text": "You lost your horse at the ford two days ago and walk everywhere now."},
                 {"id": "T2", "text": "You carry sealed letters for the magistrate of the next town."},
                 {"id": "T3", "text": "You kept a lighthouse on the far coast for six winters before you took to the roads.",
                  "about": "the lighthouse, the coast and the sea, her years keeping a light"}]}
T1, T2, T3 = (r["text"] for r in OWN["knows"])
check("1. the startup check takes a block with an `about` row", data_check.authored_problems(OWN) == [], data_check.authored_problems(OWN))
got = data_check.authored_problems({**OWN, "knows": [{"id": "T9", "text": "Something you know.", "about": " "}]})
check("...and refuses a row whose `about` is empty", any("about" in p for p in got), got)
_written = getattr(authored, "written", None)
if _written is not None:
    authored.written = lambda: [*_written(), (OWN, None)]
g, ws = game("authored_knows_861")
own = authored.make(OWN, ws.world)
with ws.operation("test", "the test's own person at the hall"):
    ws.store.save_npc(own)
    pulse.move_npc(ws.store, ws.store.load_npc(own.id), HALL)
ws.enter(HALL)
ws.refresh_present()
check("...she stands at the hall", any(p.id == own.id for p in ws.present), [p.id for p in ws.present])
n, _ = say(ws, "Which road goes north from here?", own.id)
req = last(n, "NPCReply")
part = also_knows(req)
check("...a line to her carries her two rows without `about`, with the lines she is handed", T1 in part and T2 in part, part[:600] or req[:600])
check("...and not the row with `about`, the line not being about it", T3 not in req)
check("...never as a fact of WHAT YOU KNOW", "T1" not in what_you_know(req) and T1 not in what_you_know(req), what_you_know(req))
n, _ = say(ws, "Did you ever keep a lighthouse out on the coast?", own.id)
req = last(n, "NPCReply")
check("...a line about the third's subject carries it as well, with the two", T3 in also_knows(req) and T1 in also_knows(req), also_knows(req)[:600])
n, _ = say(ws, "Is the bread at the market fresh today?", own.id)
check("...and the next line, not about it, does not", T3 not in last(n, "NPCReply") and T1 in last(n, "NPCReply"))
LAMP = unasked.Moment("m861", "The stranger has just asked aloud about the old lighthouse on the coast, and the sea.",
                      know=("The lamp there has not been lit since spring.",), tells=(unasked.Tell("nobody keeps it now"),))
ws.command = lambda text: ws.remark_due(own.id, LAMP, of=ws.acting)
n = len(ASKED)
ws.play("#remark861")
del ws.command
rem = last(n, "NPCVoice")
check("...something said unasked about the third's subject is told what its moment says bears on it, and none of her rows", "KNOW: " + LAMP.know[0] in rem
      and not any(t in rem for t in (T1, T2, T3)), rem[-600:])

# a person with no authored block: their request does not change by a byte
clerk = next((p for p in ws.present if p.role == "guild_clerk"), None)
check("(the clerk is at the hall)", clerk is not None, [p.role for p in ws.present])
check("(npc/authored.py has written(), the one list of written people)", _written is not None)
if clerk is not None and _written is not None:
    def built(blocks):
        authored.written = blocks
        try:
            t = ws.talk_request(clerk, ws.acting, "Is the board busy today?", convo=[], stance="")
            a = dict(t.args)
            r = life.reply_request(clerk, ws.store, ws.world, ws.catalog, a.pop("convo"), a.pop("player_text"), a.pop("extra"), **a)
            return r.prompt.render()
        finally:
            authored.written = lambda: [*_written(), (OWN, None)]
    check("...a person with no authored block: their request is the same byte for byte with the list of blocks empty",
          built(lambda: []) == built(lambda: [*_written(), (OWN, None)]))
g.close()
if _written is not None:
    authored.written = _written

# ---------------------------------------------------------------- 2. her record at the hall, a character at `met`
stub.a_NPCVoice = lambda u, k: {"passage": '"I took you for one of mine. I\'m Maren Holt. The clerk there signs people up." She lowers the hand.'}
g, ws = game("authored_knows_861_her", never=False)
n = len(ASKED)
stub.plan = [{"kind": "look"}]
ws.play("I look around the hall.")
stub.plan = None
rem = last(n, "NPCVoice")
check("2. (her approach in the hall, f859: stage met, her record here)", mentor.stage(ws.player) == "met" and any(p.id == "maren" for p in ws.present),
      (mentor.stage(ws.player), [p.id for p in ws.present]))
check("...her remark at the approach is told what bears on it, her late party, and none of the rows she answers from",
      "KNOW: " + next(r for r in M["day"] if r["id"] == "meet")["know"][0] in rem and not any(v in rem for v in K.values()), rem[-800:])
check("...and no line of where the lesson stands", rem and not any(v in rem for v in L.values()), [k for k, v in L.items() if v in rem])
named = regard.of(ws.store.load_npc("maren"), ws.acting).name_known
check("...(her name given)", named)
n, rows = say(ws, "Hello again. What keeps you in Parth?", "maren")
req = last(n, "NPCReply")
part = also_knows(req)
check("...a line to her at `met`: K1 to K4 word for word, with the lines she is handed", all(K[k] in part for k in ("K1", "K2", "K3", "K4")), part[:900] or req[:600])
check("...and L2", L["met"] in part, part[:900])
check("...not K5, and no other L line", K["K5"] not in req and not any(v in req for k, v in L.items() if k != "met"),
      [k for k, v in L.items() if v in req and k != "met"])
check("...her card holds no 'first contract'", "first contract" not in req.split("THIS CONVERSATION SO FAR", 1)[0].split("RIGHT NOW YOU ALSO KNOW")[0])
check("...the ordinary reply answers: no mentor_chat task, no MentorReply", not asked(n, "MentorReply") and not asked(n, "MentorLines")
      and not asked(n, "MentorSpeech") and bool(req), sorted({t for t, _ in ASKED[n:]}))
check("...and no mentor_* handler in the turn log", rows and not any(str(r.get("handled_by", "")).startswith("mentor") for r in rows),
      [r.get("handled_by") for r in rows])
check("...WHAT YOU KNOW holds no K row", not any(f"[{k}]" in req for k in K) and not any(K[k] in what_you_know(req) for k in K), what_you_know(req))
n, _ = say(ws, "Why do you help newcomers like me?", "maren")
check("...a line asking why she helps newcomers carries K5", K["K5"] in also_knows(last(n, "NPCReply")), also_knows(last(n, "NPCReply"))[:900])
check("...and, she having answered them once since her remark, no L2 now (spoken to more than once)", L["met"] not in last(n, "NPCReply"))
stub.reply_extra = {"speech": "My party's out of the capital and was due in Parth days ago. They have not come and sent no word, so I'm staying some days yet.",
                    "reveals": ["K1"]}
say(ws, "Are you waiting on someone?", "maren")
stub.reply_extra = None
check("...a reply that says K1's content and names it: no 'K1' in the character's knowledge", "K1" not in ws.player.character.knowledge
      and "K1" not in ws.store.load_player().character.knowledge, ws.player.character.knowledge)

# the reader's request: by her name for one given it, by her look for one not
n, _ = say(ws, "Hello there.", "maren")
plan = last(n, "ActionPlan")
check("...the reader's request lists her by her name, with her record's id, for one given it", "maren:" in plan and mentor.NAME in plan,
      [x for x in plan.splitlines() if "maren" in x.lower()])
hers = ws.store.load_npc("maren")
with ws.operation("test", "a character not given her name"):
    regard.own(hers, ws.acting).name_known = False
    ws.store.save_npc(hers)
    ws.reread_here()
n, _ = say(ws, "Hello there.", "maren")
plan = last(n, "ActionPlan")
people = plan.split("PEOPLE HERE:", 1)[1].split("\nPEOPLE ELSEWHERE", 1)[0] if "PEOPLE HERE:" in plan else ""
check("...and by her look, with her record's id, and nowhere among the people by her name, for one not given it",
      "maren: an armored woman" in people.lower() and "Maren" not in people and "Holt" not in people, people)
# (f867) the request keeps this character's last exchanges as they were shown (c138); those from before her name was taken
# away named her, so the whole request is read once they have left that window
from engine.candidates import I as _reading                                                # noqa: E402
for _ in range(_reading["recent_inputs"]["turns"]):
    n, _ = say(ws, "Hello there.", "maren")
plan = last(n, "ActionPlan")
check("...(f867) and once the exchanges heard under her name have left the request's window, neither word of her name is anywhere "
      "in the reader's request for one not given it, her posting's title included",
      bool(plan) and "Maren" not in plan and "Holt" not in plan, [x for x in plan.splitlines() if "Maren" in x or "Holt" in x])
with ws.operation("test", "her name given again"):
    hers = ws.store.load_npc("maren")
    regard.own(hers, ws.acting).name_known = True
    ws.store.save_npc(hers)
    ws.reread_here()

# at `met` with the badge already on them; skipped; done by walking off
def request_for(who, line="Hello there."):
    """Her reply's request for the character `who`, built directly (doc 45 section 2: the turn plays the acting character only)."""
    npc = ws.store.load_npc("maren")
    t = ws.talk_request(npc, who, line, convo=[], stance="")
    a = dict(t.args)
    return life.reply_request(npc, ws.store, ws.world, ws.catalog, a.pop("convo"), a.pop("player_text"), a.pop("extra"), **a).prompt.render()


ws.player.guild_rank = "F"
req = request_for(ws.acting, "What now?")
ws.player.guild_rank = ""
check("3. at `met` with the badge on them (signed, the tail not yet run): no L line, and the request does not also say they wear none",
      not any(v in req for v in L.values()) and "wears no guild badge" not in req and "wears a guild badge" in req,
      [k for k, v in L.items() if v in req])
ws.player.mentor["skipped"] = True
ws.store.save_player(ws.player)
n, _ = say(ws, "Hello there.", "maren")
req = last(n, "NPCReply")
check("...a character carrying `skipped`: no L line (she still knows her own: K1)", not any(v in req for v in L.values()) and K["K1"] in req,
      [k for k, v in L.items() if v in req])
ws.player.mentor = {"stage": "done"}
ws.store.save_player(ws.player)
n, _ = say(ws, "Hello there.", "maren")
req = last(n, "NPCReply")
check("...a character at `done` by walking off (the migrated shape): no L line", bool(req) and not any(v in req for v in L.values()),
      [k for k, v in L.items() if v in req])
ws.player.mentor = {"stage": "done", "troll_done": True}
ws.store.save_player(ws.player)
n, _ = say(ws, "Hello there.", "maren")
req = last(n, "NPCReply")
check("...a character at `done` whose lesson ran to its end (troll_done): L5", L["harvest"] in req and
      not any(v in req for k, v in L.items() if k != "harvest"), [k for k, v in L.items() if v in req])
fn = getattr(mentor, "stands_line", None)
probe = ws.player.model_copy(deep=True)
probe.guild_rank = ""
once = regard.Regard(met=True)                                # met by her remark, no reply of hers yet
more = regard.Regard(met=True, last_talk_at=ws.minutes - 5)   # she has replied to them since
never = regard.Regard()
armed = probe.character.model_copy(deep=True)
bare = probe.character.model_copy(deep=True)
bare.equipment = {k: v for k, v in (bare.equipment or {}).items() if k != "main_hand"}
for st, seen, rank, char, extra, want, what in (
        ("harvest", more, "F", armed, {}, L["harvest"], "L5"), ("hunt", more, "F", armed, {}, L["hunt"], "L4"),
        ("board", more, "F", armed, {}, L["board"], "L3, the hunt not held"),
        ("board", more, "F", armed, {"_hunt": True}, "", "none, the hunt held"),
        ("", never, "", armed, {}, L[""], "L1, armed and with no rank"), ("", never, "", bare, {}, "", "none, empty-handed"),
        ("", never, "F", armed, {}, "", "none, with a guild rank"),
        ("met", once, "", armed, {}, L["met"], "L2, spoken to once, no rank"), ("met", more, "", armed, {}, "", "none, spoken to more than once"),
        ("met", never, "", armed, {}, "", "none, never spoken to"), ("met", once, "F", armed, {}, "", "none, with a guild rank"),
        ("done", more, "F", armed, {"troll_done": True}, L["harvest"], "L5, the lesson run to its end"),
        ("done", more, "", armed, {}, "", "none, walked off or released")):
    extra = dict(extra)
    probe.quests = [{"mentor": True}] if extra.pop("_hunt", False) else []     # (f861) her hunt held or not
    probe.mentor = {"stage": st, **extra} if st else dict(extra)
    probe.guild_rank, probe.character = rank, char
    got = fn(probe, seen) if fn else None
    check(f"...stands_line at '{st}': {what}", got == want, got)
probe.mentor, probe.guild_rank, probe.character = {"stage": "met", "never": True}, "", armed
check("...`never`: none", fn is not None and fn(probe, once) == "")
check("...her mapping of L1, in the data, is the owner's word for word", mentor.M["stands"][""] == "You watch who comes into Parth. An armed stranger with no guild badge gets taken for a bandit here.")

# ---------------------------------------------------------------- 4. rule 8: a second character beside the first
ws.player.mentor = {"stage": "met"}
ws.store.save_player(ws.player)
c1, c2 = simlib.two_characters(ws)
hers = ws.store.load_npc("maren")
with ws.operation("test", "her regard for the second"):
    regard.meet(hers, c2.id, ws.minutes - 30)
    regard.own(hers, c2.id).trust = 32
    regard.own(hers, c1.id).trust = 70
    ws.store.save_npc(hers)
town = pulse.town_of(ws.world, ws.player.location)
ws.characters = lambda: [c1, c2]
REP1, REP2 = 15, -40                                           # (f861) reputations whose words differ, so the pin below can tell them apart
ws.player.reputation[town] = REP1
for first_st, second_st in (("hunt", "board"), ("board", "hunt"), ("met", "met")):
    ws.player.mentor = {"stage": first_st}
    other = simlib.stood_beside(ws, c2.id, mentor={"stage": second_st}, guild_rank="", reputation={town: REP2})
    words1 = ws.reputation_words(town)
    ws.player.reputation[town] = REP2
    words2 = ws.reputation_words(town)                          # what the second's own reputation reads as
    ws.player.reputation[town] = REP1
    check("(the two characters' reputations in the town read differently)", words1 != words2, (words1, words2))
    before = (ws.store.load_npc("maren").model_dump(), ws.player.model_dump(), other.model_dump())
    second, first = request_for(c2.id), request_for(c1.id)
    after = (ws.store.load_npc("maren").model_dump(), ws.player.model_dump(), other.model_dump())
    del ws.player_of
    if first_st == second_st:
        check("4. rule 8, both at `met`: the second, spoken to once (her remark alone), is handed L2; the first, answered since, nothing",
              L["met"] in second and L["met"] not in first, ([k for k, v in L.items() if v in second], [k for k, v in L.items() if v in first]))
    else:
        check(f"4. rule 8, the second at `{second_st}`: the second's own stage's line, not the first's", L[second_st] in second
              and L[first_st] not in second, [k for k, v in L.items() if v in second])
        check(f"...the first at `{first_st}`: the first's line", L[first_st] in first and L[second_st] not in first,
              [k for k, v in L.items() if v in first])
    check("...the second's own regard, and the first's", "You are wary of them." in second and "You trust them." not in second
          and "You trust them." in first, second.split("THE PERSON IN FRONT OF YOU")[1][:200] if "THE PERSON IN FRONT OF YOU" in second else second[:300])
    check("pinned, the known fault (npc_context_parts' old reads are the scene's, doc 45 rule 2): the second's request carries the scene's "
          "character's regard by the town, and not the words its own reputation gives",
          f"How people around here regard the stranger: {words1}." in second
          and f"How people around here regard the stranger: {words2}." not in second, (words1, words2))
    check("...neither record, nor hers, changed by the other's request", before == after)
del ws.characters
g.close()

print("ALL PASS" if not bad else "FAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
