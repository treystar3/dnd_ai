"""(f859) Her meeting is one approach, said at the end of the turn that first finds the character in Parth (docs/design/48 row M7, its
first commit M7a; the owner's decisions in doc 48 "Her first interaction, beat by beat", beat 1, and "Where the lesson stands"). The
class is a person who comes over to a character at the end of a turn (WorldScene.bring_over): placed where the character stands, a
ledger row, one passage from a brief, one remark of a moment (f1054); who may be approached and when is the caller's (mentor_tick). Held,
through turn() with the stub, in Parth:
- a new character's first typed line is read and done as what it says, nothing taken and no question open; at its end one passage,
  her remark after it, stage `met`, her record where they stand and among the people here, "an armored woman" before her words and
  her name after them when they carry it; the next line is read as what it says; once, ever;
- (f1054) what she says is the first row of her day true of the moment (mentor.yaml day, engine/mentor.py moment_of): the remark made
  to fail, its written lines with her name, which is then known, each true where it is said: in the street, armed or not, in a room,
  in the hall itself (the clerk to see, no hall to go to), and to one with a badge (the hunt, stage `board`, no fault); each row
  is marked on the record of everyone it was said to, and on nobody else's;
- not approached: `never`, `skipped`, level 13, a contract handed in, another town, outside 8 to 22 (approached later inside them),
  in a fight, mid-talk (approached on the turn after the talk ends), a map arrival through the pane (approached at the end of the
  next typed line);
- she stays while they stay: they walk to another part of Parth and at that turn's end her record is at the hall;
- from the approach to the floor's first hold, counting her at every step (doc 48 "Order"): one where she is on the page, never two,
  and no "heads off" line anywhere;
- a character with a badge: stage `board` at the approach, the posting there, one of her that turn and the next (f862: her record
  stays beside them at `board`);
- the journal by viewer (J3 at `met`, J1 at `board`, J2 after the old end, one entry each time); her label by viewer
  (entities.identity, mentor_label); at `hunt` (f862: from the taking), nothing finds her record (a reply naming her, a search,
  people elsewhere);
- a person of the test's own brought over by the same step; the join by the pane (f862: stage `board` at once) and the hunt taken by
  the pane before the tick;
- migration 19 on a copied save (an old save whose lesson ended is marked as her moving on; one skipped is not); doc 45 rule 8's
  cases (f862: with the first at `board` she comes over to the second; at `hunt` the second sees none of her, KNOWN); an armed lead
  with an empty-handed second is spoken to of no weapon;
- one she has met: the acting character, a second by id, one with a badge (stage `board`); her leaving alive is the campaign's
  mark (mentor.moved_on), and a death is never it, even in the words data has for her leaving;
- the desk rule read at `met`: the silver handed to the clerk joins; at '' with `never` it is talk; a second at `met` joins by their id.
Run: python tools/sim/approach_859_test.py"""
import json
import sqlite3
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 859)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc                                                                    # noqa: E402
uc.put("status_block", lambda *a, **k: None)
uc.put("combat_state", lambda *a, **k: False)
from engine import combat, entities, ledger, mentor, money, operation, pulse, quests, regard, retrieval, routines, truth   # noqa: E402
from npc import unasked                                                                    # noqa: E402
from npc.models import NPC                                                                 # noqa: E402
from storage import migrations                                                             # noqa: E402
from storage.campaign import CampaignStore                                                 # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


M = mentor.M
MEET = M.get("meeting") or {}
SQUARE, PLOUGH, HALL = "trading_square", "tilted_plough", "guild_house"
FEE = money.words(quests.G["joining_fee"])
ORDER = []                                                   # what reached the page, in order: (kind, label, words); "says" in someone's card
uc.put("narrate", lambda t, speaker="", **k: ORDER.append(("says" if speaker else "narrate", speaker, str(t))))
uc.put("npc_says", lambda label, speech, gesture="": ORDER.append(("npc_says", label, str(speech))))
uc.put("say", lambda t, s="", *a, **k: ORDER.append(("say", s, str(t))))
uc.put("dialogue", lambda b, s, t, a: ORDER.append(("say", s, str(t))))
uc.put("note", lambda m, *a, **k: ORDER.append(("note", "", str(m))))
ASKED = []                                                   # (title, the request's user text)
FAIL = set()
real = simlib.below()


def chat(**k):
    title = k["format"].get("title")
    ASKED.append((title, "\n".join(str(m.get("content", "")) for m in k["messages"] if m.get("role") == "user")))
    if title in FAIL:
        raise ConnectionError("the model server cannot be reached")
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)
ROWS = []                                                    # the ledger's rows as they are added
_add = ledger.add
ledger.add = lambda *a, **k: (ROWS.append(dict(k, kind=a[0] if a else k.get("kind"))), _add(*a, **k))[1]
routines.away = lambda *a, **k: False                        # who is here is the test's to say
HEAD = M["approach"]["look_event"].split(",")[0][:40]        # the brief's opening words, as the narrator is handed them
TOLD = [0]


def narration(u, k):
    TOLD[0] += 1                                             # a passage of its own each time, so none is sent back as said before
    return {"text": f"A broad woman in plate crosses to you through the crowd, passage {TOLD[0]}." if HEAD in u
            else f"The square is busy with the last of the day, passage {TOLD[0]}."}


stub.a_Narration = narration
NAMED = ('"I took you for one of mine. They\'re late, and it\'s been turnips. I\'m Maren Holt." She lowers the hand. "The guild house is the old granary, the clerk there signs '
         'you up, and there are wolves on the board."')          # each thing any row of her approach has her tell, so none is asked for again
VOICE = [NAMED]
stub.a_NPCVoice = lambda u, k: {"passage": VOICE[0]}


def game(name, location=SQUARE, minutes=240, notes=False, **fields):          # (minute 0 is 08:00: noon, the clerk and the baker at work)
    g = simlib.campaign(name, seed=859, location=location, minutes=minutes, never_mentor=False)
    ws = g.scene
    ws.open_world()
    if not notes:
        simlib.notes_seen(ws)
    ws.player.character.coins = 5000
    for k, v in fields.items():
        if k == "mentor":
            ws.player.mentor.update(v)
        else:
            setattr(ws.player, k, v)
    ws.store.save_player(ws.player)
    ws.enter(location)
    return g, ws


def line(ws, text="I look around.", plan=None):
    stub.plan = plan or [{"kind": "look"}]
    try:
        return ws.play(text)
    finally:
        stub.plan = None


def rec(ws):
    return ws.store.load_npc("maren") if ws.store.npc_exists("maren") else None


def present(ws):
    return "maren" in [n.id for n in ws.present]


def hers(ws, who=None):
    """Her on the page for the character `who`: her record among the people here, plus the old flow's her (mentor_with)."""
    who = who or ws.acting
    here = present(ws) if who == ws.acting else False
    return int(here) + int(ws.mentor_with(who))


def passages(n):
    return [a for a in ASKED[n:] if a[0] == "Narration" and HEAD in a[1]]


def remarks(n):
    return [a for a in ASKED[n:] if a[0] == "NPCVoice"]


def spoken(o):
    return [x for x in ORDER[o:] if x[0] == "says"]


ROW = {tuple(r["when"].get(k) for k in ("badge", "place", "armed")): r for r in M["day"] if r["when"]["event"] == "approach"}
STREET, STREET_BARE, ROOM, IN_HALL, BADGED = ((False, "street", True), (False, "street", False), (False, "room", True), (False, "hall", None), (True, None, None))


def meets(which, weapon="longsword"):
    """The moment a row of her approach makes, for one who does not know her and holds a `weapon`."""
    return unasked.moment(ROW[which], {"who": "an armored woman", "fee": FEE, "weapon": weapon, "weapon_a": f"a {weapon}"})


def handed(a, which):
    """Was what she was asked to say this row's: what had happened, what is around, and each thing to tell."""
    m, asked = meets(which), remarks(a)[-1][1] if remarks(a) else ""
    return f"WHAT HAS HAPPENED: {m.happened}" in asked and f"AROUND: {m.around}\n" in asked and "; ".join(t.tell for t in m.tells) in asked


def heads_off():
    return [x for x in ORDER if "heads off" in x[2]]


def stage(ws, who=None):
    return mentor.stage(ws.player_of(who or ws.acting))


check("the meeting's words are in data: a row for each case of it, in which she took you for one of her own and says her name, the arrival's "
      "line with its label", {STREET, STREET_BARE, ROOM, IN_HALL, BADGED} <= set(ROW) and all("She took you for one of her own party" in r["happened"]
      and "Maren Holt." in [t["line"] for t in r["tells"]] for r in ROW.values()) and MEET == {"arrived": "{label} comes over to you."}, (list(ROW), MEET))
check("the journal's three lines are in data, J1 to J3 word for word from doc 48", (M.get("journal") or {}).get("lesson", "").startswith(
      "A-rank adventurer out of the capital, waiting in Parth for a party that is late.") and (M.get("journal") or {}).get("known") ==
      "An adventurer out of the capital, waiting in Parth for a party that is late." and "fought a troll beside you in the Greywood"
      in (M.get("journal") or {}).get("after", ""), M.get("journal"))
from engine import data_check                                                              # noqa: E402
got = data_check.meeting_problems({"name": "Maren Holt", "meeting": {"arrived": "she comes"}, "journal": {"lesson": "a " + chr(0x2014) + " b", "after": "b"}})
check("the startup check refuses a dash, an arrival without its label, a journal line missing", any("dash" in p for p in got) and any("{label}" in p for p in got)
      and any("journal.known" in p for p in got) and data_check.meeting_problems() == [], got)
nameless = [{**r, "tells": [t for t in r["tells"] if t["line"] != "Maren Holt."]} if r is ROW[STREET] else r for r in M["day"]]
bare = [{**r, "around": "your {weapon}"} if r is ROW[STREET_BARE] else r for r in M["day"]]
got = [data_check.day_problems({**M, "day": d}) for d in (nameless, bare, None)]
check("...and an approach whose written lines do not give her name, a weapon spoken of to one with none, a day with no rows",
      any("name" in p for p in got[0]) and any("{weapon}" in p for p in got[1]) and got[2] and data_check.day_problems() == [], got)
from scenes.world import WorldScene                                                        # noqa: E402
check("the approach's step is the scene's (bring_over), and her old door is out of the table",
      hasattr(WorldScene, "bring_over") and not any(i.name == "mentor_intercept" for i in WorldScene.INTERCEPT_TABLE))

# ---------------------------------------------------------------- 1. the first typed line in Parth, read as what it says, then she comes over
g, ws = game("approach_859", notes=True)
LOOKED = []
_look = ws.on_look
ws.on_look = lambda intent, text: (LOOKED.append(text), _look(intent, text))[1]
check("(her record is made at the opening, in no place; the character at stage '')", rec(ws) is not None and stage(ws) == "", stage(ws))
o, a, r0 = len(ORDER), len(ASKED), len(ROWS)
line(ws, "I look around the square.")
n = rec(ws)
check("1. the line is read and done as what it says: the look ran, nothing was taken, no question is open",
      LOOKED == ["I look around the square."] and not ws.store.load_question(), (LOOKED, ws.store.load_question()))
check("...at its end she has come over: stage met, her record where they stand and among the people here",
      stage(ws) == "met" and n is not None and n.location == SQUARE and present(ws) and "maren" in ws.store.load_place(SQUARE).residents,
      (stage(ws), n.location if n else None, [x.id for x in ws.present]))
check("...one passage, from the brief that exists, and one remark, of her row for the street and one armed", len(passages(a)) == 1 and len(remarks(a)) == 1
      and handed(a, STREET), (len(passages(a)), [r[1][-700:] for r in remarks(a)]))
told = [x for x in ORDER[o:] if x[0] in ("narrate", "says")]
first_words = next((i for i, x in enumerate(told) if x[0] == "says"), -1)
check("...her words after the passage, under her name now that they carry it", first_words > 0 and told[first_words][1] == mentor.NAME
      and "Maren Holt" in told[first_words][2], told)
arrived = [x for x in ROWS[r0:] if x["kind"] == "arrived"]
check("...the arrival's row says her as the character knew her before her words: 'An armored woman comes over to you.'",
      len(arrived) == 1 and arrived[0].get("say") == "An armored woman comes over to you." and arrived[0].get("of") == ws.acting, arrived)
check("...the narrator is not handed her name for the passage", passages(a) and "Maren" not in passages(a)[0][1])
check("...her regard for them: met, and her name given", regard.of(n, ws.acting).met and regard.of(n, ws.acting).name_known)
print("   the page on the turn she walks up:", [(k, (l + ": " if l else "") + w[:50]) for k, l, w in ORDER[o:]], file=sys.__stdout__)
o, a = len(ORDER), len(ASKED)
LOOKED.clear()
line(ws, "I look at the well.")
check("the next line is read as what it says, and she does not come over again (once, ever)", LOOKED == ["I look at the well."]
      and not passages(a) and not remarks(a) and stage(ws) == "met" and present(ws), (LOOKED, len(passages(a)), len(remarks(a))))
check("...one of her on the page", hers(ws) == 1, hers(ws))
line(ws, "I walk to the Tilted Plough.", [{"kind": "move", "destination": PLOUGH}])
n = rec(ws)
check("she stays while they stay: they walk to another part of Parth, and at that turn's end her record is at the hall",
      ws.player.location == PLOUGH and n.location == HALL and "maren" in ws.store.load_place(HALL).residents
      and "maren" not in ws.store.load_place(SQUARE).residents and not present(ws), (ws.player.location, n.location))
check("...and no line says she heads off", not heads_off(), heads_off())
g.close()

# ---------------------------------------------------------------- 2. (f1054) the remark fails: her row's written lines, each true where it is said
FAIL.add("NPCVoice")
for label, which, told, kw in (("in the street, to one armed", STREET, ["longsword", "granary", "cart"], {}),
                               ("in a room, where there is no street and no cart", ROOM, ["longsword", "granary", "door"], {"location": PLOUGH}),
                               ("in the hall itself, the clerk to see and no hall to go to", IN_HALL, ["clerk", "door"], {"location": HALL}),
                               ("to one with a badge, the hunt", BADGED, ["wolf", "Greywood", "cart"], {"guild_rank": "F"})):
    g, ws = game(f"approach_859_fall_{which[1] or 'badge'}", **kw)
    o, a = len(ORDER), len(ASKED)
    line(ws)
    lines = unasked.lines_of(meets(which))
    check(f"2. the remark fails: her written lines, {label}", [x[2] for x in spoken(o)] == [f'"{lines}"'] and all(w in lines for w in ["Maren Holt", *told])
          and ("granary" in lines) == ("granary" in told), spoken(o))
    check("...asked for with that row and nothing of another's", handed(a, which) and ("street" in remarks(a)[-1][1].split("AROUND:")[-1]) == (which == STREET), remarks(a)[-1][1][-700:])
    check("...her name known, she has come over, no fault, and the row kept as told", regard.of(rec(ws), ws.acting).name_known and present(ws) and not ws.last_failure
          and stage(ws) == ("board" if which == BADGED else "met") and regard.of(rec(ws), ws.acting).told == ["meet"], (stage(ws), ws.last_failure, rec(ws).regard))
    if which == BADGED:
        check("...with a badge: the posting there, one of her that turn, her record beside them and no old flow's her",
              ws.player.mentor.get("posting") and present(ws) and not ws.mentor_with(ws.acting), hers(ws))
        line(ws, "I look at the well.")
        check("...and the next: (f862) her record still beside them at board, no old flow's her", present(ws) and not ws.mentor_with(ws.acting)
              and rec(ws).location == SQUARE and hers(ws) == 1, (present(ws), rec(ws).location))
        check("...the board holds her one posting", len(ws.ensure_board()) == 1 and ws.ensure_board()[0].get("mentor"))
    g.close()
FAIL.discard("NPCVoice")

# ---------------------------------------------------------------- 3. not approached
for label, kw in (("never", {"mentor": {"never": True}}), ("skipped (read first, whatever the stage)", {"mentor": {"skipped": True}}),
                  ("another town", {"location": "willowmead"})):
    g, ws = game(f"approach_859_no_{label.split()[0]}", **kw)
    a = len(ASKED)
    line(ws)
    check(f"3. not approached: {label}", stage(ws) in ("", "done") and not passages(a) and not remarks(a) and not present(ws), stage(ws))
    g.close()
g, ws = game("approach_859_no_level")
ws.player.character.level = 13
a = len(ASKED)
line(ws)
check("3. not approached: level 13", stage(ws) == "" and not passages(a), stage(ws))
g.close()
g, ws = game("approach_859_no_done")
ws.player.guild_done = {"F": 1}
a = len(ASKED)
line(ws)
check("3. not approached: a contract ever handed in", stage(ws) == "" and not passages(a), stage(ws))
g.close()
g, ws = game("approach_859_hours", minutes=15 * 60 + 30)        # (minute 0 is 08:00: this is 23:30)
a = len(ASKED)
line(ws)
check("3. not approached outside 8 to 22", stage(ws) == "" and not passages(a), stage(ws))
ws.store.meta.minutes = 1440 + 60                            # the next morning, 09:00
line(ws)
check("...approached on a later turn inside them", stage(ws) == "met" and len(passages(a)) == 1, stage(ws))
g.close()
g, ws = game("approach_859_fight")
with ws.operation("test", "a fight under way"):
    ws.combat = NS(fight=NS(over=""))
    ws.mentor_tick()
    ws.combat = None
check("3. not approached in a fight", stage(ws) == "" and not ws.remarks and not present(ws), stage(ws))
g.close()
g, ws = game("approach_859_talk")
other = next(x for x in ws.present if x.id != "maren")
a = len(ASKED)
line(ws, "I ask how the day goes.", [{"kind": "talk", "target": other.id, "speech": "How goes the day?"}])
check("3. not approached mid-talk with someone", ws.partner is not None and stage(ws) == "" and not passages(a), (ws.partner, stage(ws)))
with ws.operation("test", "the talk ends"):
    ws.end_conversation()
line(ws)
check("...approached on the turn after the talk ends", stage(ws) == "met" and len(passages(a)) == 1, stage(ws))
g.close()
g, ws = game("approach_859_pane", location="south_fields", heard=["parth"])
a = len(ASKED)
ws.play("#mapgo parth")
check("3. a map arrival through the pane: in Parth, not yet approached", ws.player.location == "parth" and stage(ws) == "" and not passages(a),
      (ws.player.location, stage(ws)))
line(ws)
check("...approached at the end of the next typed line", stage(ws) == "met" and len(passages(a)) == 1 and len(remarks(a)) == 1, stage(ws))
g.close()

# ---------------------------------------------------------------- 4. from the approach to the floor's first hold, counting her at every step
g, ws = game("approach_859_play")
COUNTS = []


def count(step):
    COUNTS.append((step, hers(ws), stage(ws)))


line(ws); count("the approach")
line(ws, "I go to the guild hall.", [{"kind": "move", "destination": HALL}]); count("the walk to the hall")
check("4. she went with them to the hall: her record there, beside them", ws.player.location == HALL and rec(ws).location == HALL and present(ws))
line(ws, "I pay the fee and sign the register.", [{"kind": "join_guild"}]); count("the join")
check("...the join (a typed line): badge, stage board, (f862) her record still in the hall beside them",
      ws.rank == "F" and stage(ws) == "board" and rec(ws).location == HALL and "maren" in ws.store.load_place(HALL).residents,
      (ws.rank, stage(ws), rec(ws).location))
board = ws.ensure_board()
check("...the board holds one posting, hers", len(board) == 1 and board[0].get("mentor"), board)
line(ws, "I take the wolf hunt.", [{"kind": "accept_quest", "item": "1"}]); count("the hunt taken")
check("...taken: stage hunt, (f862) her record out of its place in the tail of the taking", stage(ws) == "hunt" and mentor.has_contract(ws.player)
      and rec(ws).location == "" and "maren" not in ws.store.load_place(HALL).residents, (stage(ws), rec(ws).location))
line(ws, "I head to the Greywood.", [{"kind": "move", "destination": "greywood"}]); count("the Greywood")
line(ws, "I search for wolves.", [{"kind": "search", "seek": "wolves"}]); count("the search")
check("...the search finds the wolves", ws.combat is not None and ws.combat.fight.mentor, ws.combat)
stub.bot = NS(combat_choice=lambda: {"kind": "attack", "target": "e0"})      # (blows traded, so one lands on them)
held = False
if ws.combat is not None:
    f = ws.combat.fight
    for e in f.enemies():
        e.max_hp = e.hp = 999
    for _ in range(25):
        ws.combat.fight.player.hp = 1
        ws.play("I attack the nearest wolf.")
        count("a round of the fight")
        if ws.combat is None or ws.combat.fight.mentor_saved:
            held = ws.combat is not None and bool(ws.combat.fight.mentor_saved)
            break
check("...the first blow the floor holds", held)
check("...after every step one of her where she is on the page, never two", all(c == 1 for _, c, _ in COUNTS), COUNTS)
check("...and no line anywhere says she heads off", not heads_off(), heads_off())
g.close()

# ---------------------------------------------------------------- 5. the journal, her label and what finds her, by viewer
g, ws = game("approach_859_journal")
line(ws)


def entries(ws):
    return [p for grp in ws.journal_data()["groups"] for p in grp["people"] if p["name"] == mentor.NAME]


e = entries(ws)
check("5. the journal at met: J3, one entry", len(e) == 1 and e[0]["line"] == (M.get("journal") or {}).get("known"), e)
line(ws, "I go to the guild hall.", [{"kind": "move", "destination": HALL}])
line(ws, "I pay the fee and sign the register.", [{"kind": "join_guild"}])
e = entries(ws)
check("...at board: J1, one entry", len(e) == 1 and e[0]["line"] == (M.get("journal") or {}).get("lesson"), e)
check("...her label to one who has her name: her name", ws.mentor_label(ws.acting) == mentor.NAME
      and entities.identity(ws, "maren").name == mentor.NAME)
line(ws, "I take the wolf hunt.", [{"kind": "accept_quest", "item": "1"}])       # (f862) her record is in no place from the taking
check("...at hunt: J1, one entry", stage(ws) == "hunt" and len(entries(ws)) == 1 and entries(ws)[0]["line"] == M["journal"]["lesson"], entries(ws))
before = rec(ws).model_dump_json()
stub.reply_extra = {"speech": "Maren Holt was in the square asking after you."}
other = next(x for x in ws.present if x.id != "maren")
line(ws, "I ask the clerk what is new.", [{"kind": "talk", "target": other.id, "speech": "What is new?"}])
stub.reply_extra = None
check("...at hunt, a townsperson's reply that names her writes nothing on her record", rec(ws).model_dump_json() == before)
o = len(ORDER)
check("...a search by her name does not answer that she is not here", ws.seek_person("Maren", "I look for Maren") is False
      and not [x for x in ORDER[o:] if "isn't here" in x[2]], ORDER[o:])
check("...she is not among the people elsewhere, nor the reader's distant people", not [r for r in ws.people_elsewhere() if r.id == "maren"]
      and not [r for r in retrieval.met_elsewhere(ws.store, []) if r.id == "maren"])
check("...and the journal lists her once", len(entries(ws)) == 1, entries(ws))
mentor.set_stage(ws.player, "done")
ws.player.mentor["troll_done"] = True
with ws.operation("test", "the old end of the lesson"):
    ws.mentor_settle(ws.acting)
e = entries(ws)
check("...after the old end (the troll fought): J2, one entry", len(e) == 1 and e[0]["line"] == (M.get("journal") or {}).get("after"), e)
check("...her leaving alive is the campaign's mark (mentor.moved_on), and the old flow's her stands for it",
      mentor.moved_on_at(ws.store) is not None and rec(ws).gone and ws.mentor_unplaced(), (mentor.moved_on_at(ws.store), rec(ws).gone))
g.close()
g, ws = game("approach_859_label", guild_rank="F")
line(ws)
with ws.operation("test", "a save from before f1054, whose remark gave no name"):
    n = rec(ws)
    regard.own(n, ws.acting).name_known = False
    ws.store.save_npc(n)
line(ws, "I look at the well.")
check("...a character at board who was given no name: 'an armored woman' from entities.identity and mentor_label",
      stage(ws) == "board" and entities.identity(ws, "maren").name == "an armored woman"
      and ws.mentor_label(ws.acting).lower() == "an armored woman", (stage(ws), entities.identity(ws, "maren").name))
check("...and no journal entry, as she gave them no name", not entries(ws), entries(ws))
row = next((p for p in truth.scene_of(ws).present_people() if p.id == "maren"), None)
check("...the truth view's row for her and the narrator's people call her 'an armored woman', never her name",
      row is not None and row.label.lower() == "an armored woman" and any(v[0].lower() == "an armored woman" for v in ws.people_view())
      and not any("Maren" in v[0] for v in ws.people_view()), (row and row.label, [v[0] for v in ws.people_view()]))
g.close()

# ---------------------------------------------------------------- 6. a person of the test's own, brought over by the same step
g, ws = game("approach_859_own", mentor={"never": True})
ws.store.save_npc(NPC(id="t859", name="Odile Fenn", people="human", role="herbalist", location=PLOUGH, epithet="a woman with a basket"))
r0, a = len(ROWS), len(ASKED)
read = []
_load = ws.store.load_npc
ws.store.load_npc = lambda nid: (read.append(nid), _load(nid))[1]
VOICE[0] = '"You look like you could use some feverfew."'
with ws.operation("test", "she comes over"):
    ws.bring_over("t859", ws.acting, brief="A woman with a basket crosses the square to the player.", say="{label} crosses over to you.",
                  moment=unasked.Moment("t859", "The woman with the basket has crossed to you.", tells=(unasked.Tell("she has feverfew", ("feverfew",), "Feverfew, love?"),)))
ws.run_passages()
ws.say_remarks("")
ws.store.load_npc = _load
VOICE[0] = NAMED
row = [x for x in ROWS[r0:] if x["kind"] == "arrived"]
check("6. a person of the test's own: placed where the character stands, among the people here",
      _load("t859").location == SQUARE and "t859" in [x.id for x in ws.present], _load("t859").location)
check("...one passage from the brief, one remark of the moment, a ledger row with their label",
      len([x for x in ASKED[a:] if x[0] == "Narration" and "A woman with a basket" in x[1]]) == 1 and len(remarks(a)) == 1
      and "WHAT HAS HAPPENED: The woman with the basket has crossed to you." in remarks(a)[0][1] and len(row) == 1 and row[0]["say"] == "A woman with a basket crosses over to you.", row)
check("...and nothing of Maren's is read", "maren" not in read, read)
g.close()

# ---------------------------------------------------------------- 7. the join by the pane; the hunt taken at met before the tick
g, ws = game("approach_859_pane_join")
line(ws)
line(ws, "I go to the guild hall.", [{"kind": "move", "destination": HALL}])
ws.play("#boardjoin")
check("7. joined by the pane: badge, (f862) stage board by the signing itself", ws.rank == "F" and stage(ws) == "board", stage(ws))
post = ws.ensure_board()
ws.play(f"#boardaccept {post[0]['id']}" if post else "#boardaccept none")
check("...her posting taken from the board by the pane, before the tick", stage(ws) == "board" and mentor.has_contract(ws.player), stage(ws))
line(ws, "I look at the board.")
check("...the next typed line's tail: stage hunt through the taking, she is in the party, one of her", stage(ws) == "hunt"
      and ws.mentor_in_party() and rec(ws).location == "" and hers(ws) == 1, (stage(ws), ws.player.party, hers(ws)))
g.close()

# ---------------------------------------------------------------- 8. migration 19
g, ws = game("approach_859_old", mentor={"never": True})
body = json.loads(g.store.player_text())
body["mentor"] = {"stage": "invite", "since": 600, "walked_off": "first", "introduced": True}
g.store._players.put(body)
g.store.save_question({"kind": "mentor", "q": "What brings you to Parth?", "data": {"stage": "proof", "actor": ws.acting}})
g.close()
path = simlib.saves_path("approach_859_old") / "campaign.db"
db = sqlite3.connect(path)
db.execute("PRAGMA user_version = 18")
db.commit()
db.close()
st = CampaignStore.open_or_create("approach_859_old")
back = st.load_player()
check("8. migration 19: the save is brought on, an open question of hers cleared, invite to met, since and walked_off gone",
      st.version == migrations.CURRENT and migrations.CURRENT >= 19 and not st.load_question() and mentor.stage(back) == "met"
      and "since" not in back.mentor and "walked_off" not in back.mentor and back.mentor.get("introduced") is True, (st.version, back.mentor))
body = json.loads(st.player_text())
body["mentor"] = {"stage": "sign"}
st._players.put(body)
st.save_question({"kind": "sale_buyer", "q": "Who buys?", "data": {}})
dict((v, f) for v, _, f in migrations.MIGRATIONS)[19](st)
check("...sign to met; another kind's question left; run again, nothing more", mentor.stage(st.load_player()) == "met"
      and (st.load_question() or {}).get("kind") == "sale_buyer")
st.close()
# (f859) the stamp reads her record alone: gone in a save from before is the old end's doing, whatever any stage says
OLD_GONE = "went south on other work, long ago"                       # words that are not data's: a save from before is read by no words
for label, m, her, second, left in (
        ("ended", {"stage": "done", "troll_done": True}, "gone", None, True),
        ("walked_off", {"stage": "done", "walked_off": "first"}, "absent", None, False),
        ("walked_off_f857", {"stage": "done", "walked_off": "first"}, "no_place", None, False),
        ("skipped", {"stage": "done", "skipped": True}, "no_place", None, False),
        ("two", {"stage": "done", "troll_done": True}, "gone", {"stage": "board"}, True)):
    name = f"approach_859_old_{label}"
    g, ws = game(name, mentor={"never": True})
    body = json.loads(g.store.player_text())
    body["mentor"] = dict(m)
    g.store._players.put(body)
    if second is not None:
        body2 = dict(json.loads(g.store.player_text()), mentor=dict(second))
        body2["character"] = dict(body2["character"], id="vessa")
        g.store._players.put(body2, "vessa")
    n = rec(ws)
    if her == "gone":
        n.location, n.gone = HALL, OLD_GONE
    g.store.save_npc(n)                                                # "no_place": as made at the opening, in no place, gone empty
    g.close()
    db = sqlite3.connect(simlib.saves_path(name) / "campaign.db")
    if her == "absent":
        db.execute("DELETE FROM npcs WHERE id = ?", (M["npc"]["id"],))    # a save from before f857 whose lesson never reached the end
    db.execute("PRAGMA user_version = 18")
    db.commit()
    db.close()
    st = CampaignStore.open_or_create(name)
    unplaced = WorldScene.mentor_unplaced(NS(store=st))
    stamped = mentor.moved_on_at(st) is not None
    if label == "ended":
        check("...(i) an old save whose record of her the old end made gone: marked, and the old flow's her stands for it", stamped and unplaced,
              (stamped, unplaced))
    elif label == "walked_off":
        check("...(ii) a character at done who walked off at her first questions, her record absent: not marked", not stamped and st.version == migrations.CURRENT
              and not st.npc_exists(M["npc"]["id"]), (stamped, st.version))
    elif label == "walked_off_f857":
        check("...(iii) the same with her record in no place and gone empty (a save of f857 or f858): not marked", not stamped and unplaced,
              (stamped, unplaced))
    elif label == "skipped":
        check("...(iv) a skipped character: not marked", not stamped, stamped)
    else:
        back2 = next((p for p in st.characters() if p.character.id == "vessa"), None)
        check("...(v) two characters, one whose lesson ended at the old end and one at board: marked, and the second's old flow has her",
              stamped and unplaced and back2 is not None and mentor.stage(back2) == "board", (stamped, unplaced, back2 and back2.mentor))
    st.close()

# ---------------------------------------------------------------- 9. doc 45 rule 8: the second case is a second character
for case in ("a", "b", "c", "d"):
    g, ws = game(f"approach_859_two_{case}", mentor={"skipped": True, "stage": "done"} if case == "a" else
                 {"stage": "board", "posting": mentor.make_contract(600)} if case == "c" else
                 {"stage": "hunt", "briefed": False, "found": False} if case == "d" else {})
    if case in ("c", "d"):
        ws.player.guild_rank = "F"
    two = simlib.stood_beside(ws, "vessa", mentor={})
    ws.characters = lambda ws=ws, two=two: [ws.player.character, two.character]
    a = len(ASKED)
    line(ws)
    n = rec(ws)
    if case == "a":
        check("9a. the first carrying skipped: the second's stage moves to met, the first's does not; her regard met for the second only",
              stage(ws, "vessa") == "met" and stage(ws) == "done" and regard.of(n, "vessa").met and not regard.of(n, ws.acting).met,
              (stage(ws, "vessa"), stage(ws)))
        check("...(f1054) her words are kept as told to the second alone", regard.of(n, "vessa").told == ["meet"] and not regard.of(n, ws.acting).told, n.regard)
    elif case == "b":
        check("9b. both new: one approach, one passage, one remark, each at met on their own record, both her regards met",
              len(passages(a)) == 1 and len(remarks(a)) == 1 and stage(ws) == "met" and stage(ws, "vessa") == "met"
              and regard.of(n, ws.acting).met and regard.of(n, "vessa").met, (len(passages(a)), len(remarks(a)), stage(ws, "vessa")))
        check("...(f1054) and kept as told to each", regard.of(n, ws.acting).told == regard.of(n, "vessa").told == ["meet"], n.regard)
    elif case == "c":
        check("9c. (f862) one at board and the other at '' beside them: her record stands free at the hall, and she comes over to the "
              "second (badged, so at board on their own record); one of her for each, her record where both stand",
              stage(ws, "vessa") == "board" and len(passages(a)) == 1 and len(remarks(a)) == 1 and n.location == SQUARE and present(ws)
              and not ws.mentor_with(ws.acting) and not ws.mentor_with("vessa") and stage(ws) == "board",
              (stage(ws, "vessa"), len(passages(a)), n.location, ws.mentor_with("vessa")))
    else:
        check("9d. one at hunt and the other at '' beside them: one of her for the first; the second is not approached; KNOWN: the second "
              "sees none of her, owed to M10a (the old flow's her is per character)",
              hers(ws) == 1 and hers(ws, "vessa") == 0 and stage(ws, "vessa") == "" and not passages(a) and n.location == "",
              (hers(ws), hers(ws, "vessa"), stage(ws, "vessa"), n.location))
    del ws.player_of
    g.close()

# ---------------------------------------------------------------- 10. the row by what they carry (f385: nobody empty-handed is told of a weapon)
FAIL.add("NPCVoice")
g, ws = game("approach_859_empty")
ws.player.character.equipment.pop("main_hand", None)
ws.store.save_player(ws.player)
o, a = len(ORDER), len(ASKED)
line(ws)
check("10. an empty-handed character is told of no weapon, in the asking or in her written lines",
      stage(ws) == "met" and handed(a, STREET_BARE) and "your " not in remarks(a)[-1][1].split("AROUND:")[-1].split("\n")[0]
      and [x[2] for x in spoken(o)] == [f'"{unasked.lines_of(meets(STREET_BARE))}"'] and "sword" not in spoken(o)[0][2], (stage(ws), spoken(o)))
g.close()
FAIL.discard("NPCVoice")
g, ws = game("approach_859_armed")
a = len(ASKED)
line(ws)
check("...an armed one is told of the weapon in their hand, by its kind", mentor.empty_handed(ws.player.character) is False and handed(a, STREET)
      and mentor.weapon_in_hand(ws.player.character) == "longsword" and "paid work for that longsword" in remarks(a)[-1][1], mentor.weapon_in_hand(ws.player.character))
g.close()
g, ws = game("approach_859_armed_and_empty")
two = simlib.stood_beside(ws, "vessa", mentor={})
two.character.equipment.pop("main_hand", None)
ws.characters = lambda ws=ws, two=two: [ws.player.character, two.character]
a = len(ASKED)
line(ws)
check("...an armed lead with an empty-handed second: the one remark said to both speaks of no weapon",
      mentor.empty_handed(ws.player.character) is False and mentor.empty_handed(two.character) and len(remarks(a)) == 1 and handed(a, STREET_BARE),
      [r[1][-700:] for r in remarks(a)])
del ws.player_of
g.close()

# ---------------------------------------------------------------- 11. one she has met is never approached as a stranger
g, ws = game("approach_859_met_first")
ws.play("#goto guild_house")
check("11. into the hall by the pane: she stands there, not yet come over", ws.player.location == HALL and present(ws) and stage(ws) == "", stage(ws))
a, r0 = len(ASKED), len(ROWS)
line(ws, "I say hello to the armored woman.", [{"kind": "talk", "target": "maren", "speech": "Hello there."}])
check("...a line to her is answered as anyone's, and she has met them", regard.of(rec(ws), ws.acting).met, rec(ws).regard)
with ws.operation("test", "the talk ends"):
    ws.end_conversation()
line(ws)
check("...then no stranger's approach: stage met, no passage, no remark, no arrival row", stage(ws) == "met" and not passages(a)
      and not remarks(a) and not [x for x in ROWS[r0:] if x["kind"] == "arrived"], (stage(ws), len(passages(a)), len(remarks(a))))
g.close()
g, ws = game("approach_859_met_second")
two = simlib.stood_beside(ws, "vessa", mentor={})
ws.characters = lambda ws=ws, two=two: [ws.player.character, two.character]
with ws.operation("test", "the second talks to her first"):
    n = rec(ws)
    regard.meet(n, "vessa", ws.minutes)                       # the mark a talk of theirs leaves on her record, by their id
    ws.store.save_npc(n)
a, r0 = len(ASKED), len(ROWS)
line(ws)
check("11b. a second character who met her first, while the first acts: the second at met with no stranger's approach; the first is "
      "approached as the stranger they are, once",
      stage(ws, "vessa") == "met" and stage(ws) == "met" and len(passages(a)) == 1 and len(remarks(a)) == 1
      and [x.get("of") for x in ROWS[r0:] if x["kind"] == "arrived"] == [ws.acting], (stage(ws, "vessa"), stage(ws), len(passages(a))))
del ws.player_of
g.close()
g, ws = game("approach_859_met_badge", guild_rank="F")
with ws.operation("test", "they talked to her before"):
    n = rec(ws)
    regard.meet(n, ws.acting, ws.minutes)
    ws.store.save_npc(n)
a, r0 = len(ASKED), len(ROWS)
line(ws)
check("11c. one she has met who carries a badge: stage board by the signing's own step, her posting there, no passage, remark or row",
      stage(ws) == "board" and ws.player.mentor.get("posting") and not passages(a) and not remarks(a)
      and not [x for x in ROWS[r0:] if x["kind"] == "arrived"], (stage(ws), len(passages(a)), len(remarks(a))))
g.close()

# ---------------------------------------------------------------- 12. her record gone (dead): a character at met released; at '' never approached
g, ws = game("approach_859_dead")
line(ws)
with ws.operation("test", "she is killed"):
    pulse.remove_npc(ws.store, ws.world, rec(ws), "killed in the square", ws.minutes, dead=True, live=())
    ws.reread_here()
line(ws)
check("12. her record dead with a character at met: released, stage done, her posting gone", stage(ws) == "done"
      and not ws.player.mentor.get("posting"), ws.player.mentor)
check("...the board is the ordinary one: no posting of hers to take", not [q for q in ws.ensure_board() if q.get("mentor")], ws.ensure_board()[:2])
check("...and none of her anywhere: not here, no old flow's her", hers(ws) == 0 and not ws.mentor_unplaced(), hers(ws))
g.close()
g, ws = game("approach_859_dead_new")
with ws.operation("test", "she is killed before they meet"):
    n = rec(ws)
    n.location = HALL
    ws.store.save_npc(n)
    pulse.remove_npc(ws.store, ws.world, n, "killed on the road", ws.minutes, dead=True, live=())
a = len(ASKED)
line(ws)
check("...at stage '' with her record dead: never approached", stage(ws) == "" and not passages(a) and not remarks(a), stage(ws))
g.close()
g, ws = game("approach_859_dead_in_words")
with ws.operation("test", "she dies, and the words for it are data's own for her leaving"):
    n = rec(ws)
    n.location = HALL
    ws.store.save_npc(n)
    pulse.remove_npc(ws.store, ws.world, n, M["npc"]["gone"], ws.minutes, dead=True, live=())
check("...a death is never her leaving, whatever its words: no mark of moving on, no old flow's her",
      rec(ws).gone == M["npc"]["gone"] and mentor.moved_on_at(ws.store) is None and not ws.mentor_unplaced(), mentor.moved_on_at(ws.store))
g.close()

# ---------------------------------------------------------------- 13. the remark's others; the journal of an old save at met
g, ws = game("approach_859_also")
try:
    ws.remark_due("maren", meets(STREET), of=ws.acting, also=["nobody_here"])
    raised = False
except ValueError:
    raised = True
check("13. a remark said 'also' to an id that is none of the scene's characters is refused, as an empty `of` is", raised and not ws.remarks)
g.close()
g, ws = game("approach_859_old_journal", mentor=dict(back.mentor))
e = entries(ws)
check("...a character migrated from invite to met, her name kept by `introduced`: one journal entry, J3", mentor.stage(ws.player) == "met"
      and len(e) == 1 and e[0]["line"] == M["journal"]["known"], e)
g.close()

# ---------------------------------------------------------------- 14. the desk rule is read at `met`, the stage that replaced `sign`
from llm.contracts import ActionIntent                                                     # noqa: E402
SILVER = "I hand over the three silver"
stub.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "it matches"}   # (the stand-in's audit agrees: its default no stands on a fee)
g, ws = game("approach_859_desk", location=HALL)
line(ws)
clerk = ws.clerk_here()
check("(at the desk at met, no badge)", stage(ws) == "met" and clerk is not None and not ws.rank, stage(ws))
line(ws, SILVER, [{"kind": "talk", "target": clerk.id, "speech": "Here you are."}])
check("14. at the desk at met: handing the clerk the silver joins", ws.rank == "F", (ws.rank, stage(ws)))
g.close()
g, ws = game("approach_859_desk_never", location=HALL, mentor={"never": True})
clerk = ws.clerk_here()
line(ws, SILVER, [{"kind": "talk", "target": clerk.id, "speech": "Here you are."}])
check("...the same line from a character at '' with `never` is read as before f859: talk, no badge (the rule is the stage's)",
      stage(ws) == "" and not ws.rank, (stage(ws), ws.rank))
g.close()
del stub.a_AuditVerdict
g, ws = game("approach_859_desk_two", location=HALL, mentor={"never": True})
clerk = ws.clerk_here()
two = simlib.stood_beside(ws, "vessa", mentor={"stage": "met"})
ws.store.save_player(two, two.character.id)  # (c336) Both desk checks use Vessa's own saved record.
said_a = [ActionIntent(kind="talk", target=clerk.id, speech="Here you are.")]
ws.join_guild_rewrite(SILVER, said_a)
first = ws.player
ws.player = two                                                # the second character's line, read by their id
said_b = [ActionIntent(kind="talk", target=clerk.id, speech="Here you are.")]
ws.join_guild_rewrite(SILVER, said_b)
acting_b = ws.acting
ws.player = first
check("...rule 8: the second, at met at the desk, joins by their own stage while the first, at '', is read as talk",
      acting_b == "vessa" and said_b[0].kind == "join_guild" and said_a[0].kind == "talk", (acting_b, said_a[0].kind, said_b[0].kind))
PAY = "I pay the quartermaster for the lantern"
other = NPC(id="q859", name="Osric Penn", people="human", role="quartermaster", location=HALL, epithet="a man behind a counter")
ws.store.save_npc(other)
ws.present = [*ws.present, other]
ws.player = two                                                # the second, at met, by their id
to_other = [ActionIntent(kind="buy", target=other.id, ware="lantern")]
ws.join_guild_rewrite(PAY, to_other)
ws.player = first
mentor.set_stage(ws.player, "met")
mine_other = [ActionIntent(kind="buy", target=other.id, ware="lantern")]
ws.join_guild_rewrite(PAY, mine_other)
to_clerk = [ActionIntent(kind="buy", target=clerk.id, ware="lantern")]
ws.join_guild_rewrite(PAY, to_clerk)
check("...the desk rule only for a line aimed at the clerk or at nobody: at met, paying another person here is not joining; aimed at "
      "the clerk it is", mine_other[0].kind == "buy" and to_clerk[0].kind == "join_guild", (mine_other[0].kind, to_clerk[0].kind))
check("...rule 8: the second at met paying another person here is not joining either", to_other[0].kind == "buy", to_other[0].kind)
del ws.player_of
g.close()

print(f"\n{len(bad)} failed" if bad else "\nall ok", file=sys.__stdout__)
sys.exit(1 if bad else 0)
