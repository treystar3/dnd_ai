"""(f1058) What comes after the lesson (docs/design/87_maren_a_mentor.md): the animal, the visits, the days lost to a death, and the letter.
The class is a person of the world who stays in a town for a time and, written in data, leaves a letter behind: a made-up buyer and a
made-up surveyor first, then the mentor, through whole inputs. By the fault each part catches:
1. days lost to a death are counted: a stay moves on by them for one the fallen character has met, and for nobody else; hers the same;
2. a letter of anyone's cannot be written in a scene, or is only when a call answers; a word that is to show that a line is there is in
   another line too, and shows nothing;
3. the wrong animal for the fight: each of them, for the fight that earns it;
4. the carving is given twice, or never when she was not there at the pay; two remarks for one visit;
5. the letter is not found at the first coming in after she has left, typed or by the map; is found twice, or after another input; is not
   on the page, or not to be read again; its draught or her name is missing; it is asked for inside an operation;
6. no call answers, the handing over fails or the game stops on it: the letter is lost, or there twice;
7. it says what is not true of the one who finds it, or was not yet true when she wrote it;
8. it is found by somebody she never went out with, or after her death; one of two characters finds the other's;
9. a letter with no words for how it lies there, or for what it is, goes unseen at start-up.
Run: python tools/sim/after_1058_test.py"""
import copy
import sys
from types import SimpleNamespace
sys.path.insert(0, "tools/sim")
from maren_day import (ASKED, DAY, HALL, HER, INN, M, ORDER, SILENT, SQUARE, at, by_her, check, draughts, end_troll, find, finish, fought, game, hers, line, pane, paid,
                       put, simlib, skin, stage, to_hall, to_wood, uc, visit, win, words)
from core.models import KeyItem
from engine import combat, data_check, inventory, mentor, noticing, pulse, regard
from npc import authored, letters
from npc.models import NPC

NOON, TEMPLE = 240, "parth_temple"
LOST = combat.RULES["death"]["days_pass"] * DAY
L = M["letter"]


# ---------------------------------------------------------------- 1. days lost to a death
def staying(ws, nid, place, days, met=True):
    """Somebody who stays at this place so many days from now, met by the acting character or not; 0 for one who lives there."""
    npc = NPC(id=nid, name=nid.title(), people="human", role="farmer", location=place, traits=[], trust=50)
    if met:
        regard.meet(npc, ws.acting, ws.minutes)
    if days:
        pulse.stay_for(npc, days, ws.minutes)
    ws.store.save_npc(npc)
    ps = ws.store.load_place(place)
    ps.residents = [*ps.residents, nid]
    ws.store.save_place(ps)


def fall(ws):
    """The character is killed in a fight, by whole inputs."""
    from scenes.combat_scene import CombatScene
    wolf = ws.world.bestiary["wolf"]
    with ws.operation("test", ""):
        ws.combat = CombatScene.begin(ws, wolf, [combat.fighter_from_creature(wolf, 1, "normal", "e0", name="wolf")], "A wolf is on you.", told="A wolf is on you.")

    def frail(f):
        f.player.hp = 1
        for e in f.enemies():
            e.hp = e.max_hp = 999
    was = ws.player.character.deaths
    for _ in range(40):
        if ws.combat is None:
            break
        put(ws, frail)
        got = fought(ws)
    assert ws.player.character.deaths == was + 1, "nobody fell"
    return got


g, ws = game("after_1058_fell", location=INN, mentor={"never": True})
with ws.operation("test", ""):
    staying(ws, "petra", TEMPLE, 2)
    staying(ws, "anders", TEMPLE, 2, met=False)
    staying(ws, "lodd", TEMPLE, 0)
    was = {i: ws.store.load_npc(i).stays_until for i in ("petra", "anders", "lodd")}
fall(ws)
now = {i: ws.store.load_npc(i) for i in was}
check("1. days lost to a death are not counted against the stay of one the fallen character has met", now["petra"].stays_until == was["petra"] + LOST
      and not now["petra"].gone, (was, now["petra"].stays_until, ws.minutes))
check("...one they never met leaves on the day it was to be", now["anders"].stays_until == was["anders"] and now["anders"].gone, (now["anders"].stays_until, now["anders"].gone))
check("...and one who lives there is given no day to leave", now["lodd"].stays_until == 0 and not now["lodd"].gone)
g.close()


# ---------------------------------------------------------------- 2. a letter of anyone's
VERA = {"id": "vera_1058", "name": "Vera Oake", "people": "human", "role": "farmer", "gender": "female", "tier": "significant", "epithet": "a woman with a chain",
        "description": "A thin woman with a surveyor's chain.", "personality": "She measures things twice.", "voice": "Dry and exact.", "traits": ["patient"],
        "concern": "the river is not where the map has it",
        "own": {"who": "{who}, a surveyor. Dry, exact, and tired of maps.", "carries": ["a measuring chain"], "shapes": ["words_act"],
                "exchanges": [{"said": "Is it far?", "around": "a map", "shape": "words_act", "passage": '"Farther than it says." Vera turns the map round.'}]}}
TABLE = {"know": ["The river has moved, and the map has not."],
         "lines": [{"text": "I have gone to look at the river again.", "says": "river"}, {"when": {"held": True}, "text": "You held the chain, and you held it level.", "says": "chain"}]}
_written = authored.written
authored.written = lambda: [*_written(), (VERA, None)]
g, ws = game("after_1058_anyone", location=INN, mentor={"never": True})
vera = authored.make(VERA, ws.world)
letter = letters.written(TABLE, {"held": True}, [], {})


def left(who=None):
    a = len(ASKED)
    op, text = ws.asked_operation("test", "a letter is left", lambda op: ws.letter_of(vera, who or ws.acting, letter))
    return text, [x.inside for x in ASKED[a:] if x.title == "NPCLetter"]


check("2. a letter of anyone's is written in a scene, for one character", hasattr(ws, "letter_of"), "no such function: scenes/world.py letter_of")
if hasattr(ws, "letter_of"):
    LINES = "\n\n".join(t["text"] for t in TABLE["lines"])
    text, inside = left()
    check("...by one call, made inside no operation", inside == [None] and text == f"Friend,\n\n{LINES}\n\nVera Oake", (inside, text))
    SILENT.add("NPCLetter")
    text, _ = left()
    SILENT.discard("NPCLetter")
    check("...and by its lines as they are written, when no call answers", text == f"Friend,\n\n{LINES}\n\nVera Oake", text)
authored.written = _written
g.close()
sound = lambda table: letters.table_problems(table, {}, ("held",))
twice = copy.deepcopy(TABLE)
twice["lines"][1]["says"] = "level gone"
check("...a word that is to show that a line is there, and is in another line of the same letter, is refused at start-up",
      sound(TABLE) == [] and any("lines 2" in x and "gone" in x for x in sound(twice)), (sound(TABLE), sound(twice)))
twice["lines"][0]["when"], twice["lines"][1]["when"] = {"held": False}, {"held": True}
twice["lines"].append({"text": "The rest is in the tin box.", "says": "box"})
check("...but not when no letter can hold both", sound(twice) == [], sound(twice))


# ---------------------------------------------------------------- 3. the animal
def done_hunt(name, saw, location=HALL, **fields):
    """A character back at the desk with the hunt done and the troll dead, whose fights she saw so."""
    hunt = mentor.make_contract(0)
    hunt["progress"] = hunt["count"]
    g, ws = game(name, location=location, guild_rank="F", quests=[hunt], mentor={"stage": "harvest", "troll_done": True, "gave_draught": False, "at": location,
                                                                                 "given": ["draught", "hers"], "saw": {**noticing.UNSEEN, **saw}}, **fields)
    with ws.operation("test", ""):
        her = hers(ws)
        regard.meet(her, ws.acting, ws.minutes).name_known = True
        ws.store.save_npc(her)
        ws.mentor_put(her, HALL)
    return g, ws


FIGHTS = {"wolf": {"spared": 1, "downs": 1}, "hare": {"downs": 1, "guards": 3}, "hedgehog": {"guards": 3, "used": ["a", "b", "c"]}, "badger": {"hurt": 0.6, "used": ["a", "b", "c"]},
          "magpie": {"used": ["a", "b", "c"], "hurt": 0.01}, "otter": {"hurt": 0.01, "used": ["a"]}, "fox": {"guards": 1, "hurt": 0.3}}
wrong = []
for animal, saw in FIGHTS.items():
    g, ws = done_hunt(f"after_1058_{animal}", saw)
    got = paid(ws)
    kept = [k for k in ws.player.character.key_items if k.id == f"{HER}_keepsake"]
    why = mentor.seen_in([next(r for r in M["keepsakes"] if r["animal"] == animal)], ws.player.mentor["saw"])["because"]
    if len(kept) != 1 or kept[0].name != f"a small wooden {animal}" or why not in kept[0].description or animal not in by_her(got):
        wrong.append((animal, kept, by_her(got)))
    g.close()
check("3. every fight has its animal, the one for it, with why", list(FIGHTS) == [r["animal"] for r in M["keepsakes"]] and wrong == [], wrong)

# ---------------------------------------------------------------- 4. the carving, and one remark a visit
g, ws = done_hunt("after_1058_away", {"guards": 1, "hurt": 0.3})
with ws.operation("test", ""):
    her = ws.npc_by_id(HER)
    her.away_until = ws.minutes + 180
    ws.store.save_npc(her)
    ws.refresh_present()
got = paid(ws)
carved = lambda: [k.name for k in ws.player.character.key_items if k.id == f"{HER}_keepsake"]
check("4. paid while she was out, nothing is handed over and nobody speaks for her", stage(ws) == "done" and not carved() and by_her(got) == "", (stage(ws), carved(), got))
got = visit(ws, DAY + NOON)
said = [w for k, _, w in got if k == "says"]
check("...at the next visit she gives it", carved() == ["a small wooden fox"] and "You have a small wooden fox." in words(got, "note"), (carved(), got))
check("...with one thing to say for that visit", len(said) == 1, said)
had = list(ws.player.mentor["given"])
seen = [[w for k, _, w in visit(ws, n * DAY + NOON) if k == "says"] for n in (2, 3)]
check("...and never again, whatever she says at the visits after", carved() == ["a small wooden fox"] and ws.player.mentor["given"] == had and all(len(s) <= 1 for s in seen), (carved(), seen))
g.close()


# ---------------------------------------------------------------- 5. the letter
def seen_through(name, location=INN, days=5, saw=None, told_of=(), answers=None, called="", named=True, **marks):
    """A character she saw through, paid this noon, who is not where she is; she stays so many days yet."""
    g, ws = game(name, location=location, guild_rank="F", mentor={"stage": "done", "troll_done": True, "gave_draught": False, "paid": NOON, "keepsake": "fox", "at": location,
                                                                  "given": ["draught", "hers", "keepsake"], "saw": {**noticing.UNSEEN, **(saw or {})}, **marks})
    with ws.operation("test", ""):
        knows_them(ws, ws.acting, told_of, answers, called, named)
        her = hers(ws)
        pulse.stay_for(her, days, ws.minutes)
        ws.mentor_put(her, HALL)
        ws.store.save_npc(her)
    return g, ws


def knows_them(ws, who, told_of=(), answers=None, called="", named=True):
    her = hers(ws)
    r = regard.meet(her, who, ws.minutes)
    r.told, r.answers, r.knows_as, r.name_known = list(told_of), dict(answers or {}), called, named
    ws.store.save_npc(her)


def after_she_left(ws, days=2):
    at(ws, hers(ws).stays_until + days * DAY)


def found(ws, got):
    """What was found on the table in this: the page's words of it, or ""."""
    return next((w for k, _, w in got if k == "narrate" and L["found"] in w), "")


def kept(ws, who=""):
    return [k for k in ws.player_of(who or ws.acting).character.key_items if k.name == L["item"]["name"]]


g, ws = game("after_1058_day")
to_wood(ws)
find(ws)
win(ws)
skin(ws)
end_troll(ws, give=True)
line(ws, "I walk back to the guild house in Parth.", kind="move", destination=HALL)
at(ws, DAY + 120)
paid(ws)
line(ws, "I go to the Tilted Plough.", kind="move", destination=INN)
flasks, went = draughts(ws), hers(ws).stays_until
check("5. a whole day played: she is still there, and nothing is found", stage(ws) == "done" and went and not hers(ws).gone and not kept(ws), (stage(ws), went))
after_she_left(ws)
a = len(ASKED)
got = to_hall(ws)
page = found(ws, got)
check("...at the first coming in after she has left, the letter lies on the table by the door", hers(ws).gone and page and by_her(got) == "", (hers(ws).gone, got))
gave = next(r["text"] for r in L["lines"] if (r.get("when") or {}).get("gave_draught") is True)
check("...it is read there, from its first word to her name", L["lines"][0]["text"] in page and gave in page and page.endswith("Maren Holt"), page)
check("...written by one call, inside no operation", [x.inside for x in ASKED[a:] if x.title == "NPCLetter"] == [None], [(x.title, x.inside) for x in ASKED[a:]])
mine = kept(ws)
check("...it is theirs to keep, and can be read again from the pack, word for word", len(mine) == 1 and mine[0].description.startswith(L["item"]["description"])
      and page.replace(L["found"], "").strip() in mine[0].description, (mine, page))
check("...with the draught that stood on it", draughts(ws) == flasks + 1, (flasks, draughts(ws)))
badge = next(k for k in ws.player.character.key_items if "badge" in k.name)
for typed, kind, thing in (("I read the letter again.", "use", mine[0]), ("I use my guild badge.", "use", badge), ("I take out my badge.", "show", badge)):
    a = len(ASKED)
    got = line(ws, typed, kind=kind, item=thing.name)
    check(f"...typed, '{typed}' shows a kept thing's own words, with no call for them and nothing used up", got[0][0] == "narrate" and got[0][2] == thing.description
          and not [x for x in ASKED[a:] if x.title == "Narration"] and thing in ws.player.character.key_items, (got, [x.title for x in ASKED[a:]]))
got = line(ws, "I use the key to the city.", kind="use", item="the key to the city")
check("...and a thing they do not have is not one of them", "nothing like that" in words(got, "note"), got)
got = line(ws) + visit(ws, ws.minutes + DAY)
check("...and once", not found(ws, got) and len(kept(ws)) == 1 and draughts(ws) == flasks + 1, got)
g.close()

g, ws = seen_through("after_1058_map", named=False)
check("...one who never had her name", not ws.knows_her_name(ws.acting) and hers(ws).label(ws.acting) != M["name"])
after_she_left(ws)
got = pane(ws, f"#goto {HALL}")
check("...finds it by the map as by a typed line, and has her name from it", found(ws, got) and len(kept(ws)) == 1 and draughts(ws) >= 1 and hers(ws).label(ws.acting) == M["name"],
      (got, hers(ws).label(ws.acting)))
o = len(ORDER)
ws = g.reopen()
check("...and it is the page that the save, opened there, shows again", found(ws, ORDER[o:]), ORDER[o:])
ws.to_pack(inventory.make_good("wolf_meat", 2))                                                  # what the pack's search takes both for
badge, wolf = "guild badge (rank F)", "a small wooden wolf"
for name in (badge, wolf):
    ws.to_keys(KeyItem(id=name, name=name, description=f"It is {name}."))
for kind, typed, thing in (("drop", "I drop my guild badge.", badge), ("sell", "I sell the wooden wolf.", wolf), ("store", "I put the wooden wolf in the box.", wolf),
                           ("use", "I look over the wooden wolf.", wolf)):
    got = line(ws, typed, kind=kind, item=thing)
    check(f"a kept thing is not taken for something in the pack: '{typed}'", sum(i.quantity for i in ws.pack if i.good == "wolf_meat") == 2
          and (kind == "use" or f"{thing[1:]} is a key item" in words(got, "note")), (got, ws.pack))
ws.to_keys(KeyItem(id="ferry_token", name="brass ferry token", description=""))
for kind, typed in (("use", "I read the ferry token."), ("show", "I look at my ferry token.")):
    ws.partner = None
    got = line(ws, typed, kind=kind, item="brass ferry token")
    check(f"...and one that nobody wrote anything of is shown by its name, and never as an empty page: '{typed}'", words(got, "narrate") == "Brass ferry token.", got)
g.close()

# ---------------------------------------------------------------- 6. nothing is lost, nothing is there twice
g, ws = seen_through("after_1058_silent", called="Rook")
after_she_left(ws)
SILENT.add("NPCLetter")
got = to_hall(ws)
SILENT.discard("NPCLetter")
check("6. no call answers: her lines as they are written, to the name she knows", found(ws, got).split(L["found"])[-1].strip().startswith("Rook,") and L["lines"][0]["text"] in found(ws, got)
      and found(ws, got).endswith("Maren Holt") and len(kept(ws)) == 1, got)
g.close()

g, ws = seen_through("after_1058_failed")
after_she_left(ws)
flasks, real_pack = draughts(ws), ws.to_pack


def broken(*a, **k):
    raise RuntimeError("the test's own")


ws.to_pack = broken
got = to_hall(ws)
check("...the handing over fails: the coming in stands, and nothing of the letter was shown or kept", ws.player.location == HALL and not found(ws, got) and not kept(ws)
      and draughts(ws) == flasks and not ws.store.load_player().character.key_items, got)
ws.to_pack = real_pack
got = line(ws)
check("...it lies there still, and is found then, once", found(ws, got) and len(kept(ws)) == 1 and draughts(ws) == flasks + 1 and not found(ws, line(ws)), got)
g.close()

g, ws = seen_through("after_1058_crash")
after_she_left(ws)
flasks = draughts(ws)
g.crash_after_commit("letter")
stopped = False
try:
    to_hall(ws)
except BaseException:
    stopped = True
o = len(ORDER)
ws = g.reopen()
simlib.notes_seen(ws)
check("...the game stops between the keeping and the telling: it is told as the save is opened, and is there once", stopped and found(ws, ORDER[o:]) and len(kept(ws)) == 1
      and draughts(ws) == flasks + 1 and not found(ws, line(ws)), (stopped, ORDER[o:], len(kept(ws))))
g.close()

# ---------------------------------------------------------------- 7. what is true of the one who finds it
stay = SimpleNamespace(stays_until=0)
pulse.stay_for(stay, 5, NOON)                                          # the morning she writes it
BROTHER = lambda n: {"brother": {"words": "that she fought a troll", "minute": stay.stays_until - n * DAY}}
says = lambda **when: next(r["text"] for r in L["lines"] if (r.get("when") or {}) == when)
COUNTED, NEVER, GAVE, HIM = says(gave_draught=False, downs=True), says(gave_draught=False, downs=False), says(gave_draught=True), says(answered={"brother": 3})
BOUGHT, ANSA = says(answered="buy"), "Ansa"       # (f1094) what she keeps of Ansa is for whoever asks her, and no letter tells it
CASES = (
    ("caught once", dict(saw={"downs": 1}), [COUNTED.format(times="once")], [NEVER, GAVE, HIM, ANSA]),
    ("caught three times", dict(saw={"downs": 3}), [COUNTED.format(times="three times")], [NEVER, GAVE]),
    ("never caught", dict(), [NEVER], [COUNTED.format(times="once"), GAVE]),
    ("the draught given to her", dict(saw={"downs": 1}, gave_draught=True), [GAVE], [COUNTED.format(times="once"), NEVER]),
    ("whose sword it was, told when they asked", dict(told_of=["sword"]), [NEVER], [ANSA]),
    ("what they would buy", dict(answers={"buy": {"words": "a pair of dry boots", "minute": 0}}), [BOUGHT.format(buy="a pair of dry boots")], [HIM]),
    ("her brother, three days before she left", dict(answers=BROTHER(3)), [HIM], []),
    ("her brother, two days before she left: he has not answered her yet", dict(answers=BROTHER(2)), [], [HIM]))
wrong = []
for n, (what, how, there, absent) in enumerate(CASES):
    g, ws = seen_through(f"after_1058_true{n}", **how)
    after_she_left(ws, days=4)
    page = found(ws, to_hall(ws))
    if not page or any(x not in page for x in there) or any(x in page for x in absent):
        wrong.append((what, page))
    g.close()
check("7. it says what is true of the one who finds it, as it was on the morning she wrote it", wrong == [], wrong)

# ---------------------------------------------------------------- 8. whose it is
for n, (who, how) in enumerate((("one who took other work first", dict(paid=None, troll_done=False)), ("one she met and never went out with", dict(stage="met", paid=None, troll_done=False)),
                                ("one paid for the hunt, who did it with her nowhere near", dict(troll_done=False)))):
    g, ws = seen_through(f"after_1058_none{n}", **how)
    after_she_left(ws)
    got = to_hall(ws)
    check(f"8. {who} finds none", hers(ws).gone and not found(ws, got) and not kept(ws), got)
    g.close()
g, ws = seen_through("after_1058_dead")
flasks = draughts(ws)
with ws.operation("test", ""):
    pulse.remove_npc(ws.store, ws.world, hers(ws), "killed defending Parth", ws.minutes, dead=True, live=ws.live_rows())
after_she_left(ws)
got = to_hall(ws)
check("...she died before the day she was to leave: there is none", not found(ws, got) and not kept(ws) and draughts(ws) == flasks, got)
g.close()

g, ws = seen_through("after_1058_two", saw={"downs": 1}, called="Rook")
two = simlib.copy_for_guest(ws.player, "vessa")
two.character.name, two.mentor["saw"], two.location = "Vessa Lorn", {**noticing.UNSEEN, "downs": 2}, SQUARE
with ws.operation("test", ""):
    ws.store.save_player(two, "vessa")
    knows_them(ws, "vessa", called="Vessa", named=False)
after_she_left(ws)
got = to_hall(ws)
check("...of two she saw through, the one who comes in finds their own", found(ws, got).count("Rook,") == 1 and "once" in found(ws, got) and len(kept(ws)) == 1, got)
theirs = ws.store.load_player("vessa")
check("...and nothing of it is the other's", not theirs.character.key_items and "letter" not in theirs.mentor["given"] and not regard.of(hers(ws), "vessa").name_known, theirs.character.key_items)
seat = g.session.scene(g.catalog, theirs, out=uc.channel())
simlib.notes_seen(seat)
seat.maybe_encounter = lambda *a, **k: False
flasks = draughts(seat)
got = to_hall(seat)
check("...the other finds theirs when they come in, with their own words in it", found(seat, got).count("Vessa,") == 1 and "twice" in found(seat, got) and "Rook" not in found(seat, got)
      and len(kept(seat)) == 1 and draughts(seat) == flasks + 1, got)
check("...on their own record, and has her name", "letter" in ws.store.load_player("vessa").mentor["given"] and regard.of(hers(ws), "vessa").name_known and len(kept(ws)) == 1)
g.close()

# ---------------------------------------------------------------- 1. again, hers: a death does not carry them past her leaving
g, ws = seen_through("after_1058_fallen", days=1)
went, ws.player.character.last_rest = hers(ws).stays_until, INN
fall(ws)
check("1. again, hers: three days lost, and she has not left yet", not hers(ws).gone and hers(ws).stays_until == went + LOST, (went, hers(ws).stays_until, ws.minutes))
got = to_hall(ws)
check("...so there is a visit, and no letter", by_her(got) and not kept(ws), got)
g.close()
g, ws = seen_through("after_1058_woke")
ws.player.character.last_rest = HALL
after_she_left(ws)
got = fall(ws)
check("...one who wakes in the guild house after she has left finds it there", ws.player.location == HALL and hers(ws).gone and found(ws, got) and len(kept(ws)) == 1, (ws.player.location, got))
g.close()

# ---------------------------------------------------------------- 9. the start-up check
hers_with = lambda **change: data_check.day_problems({**M, "letter": {**L, **change}})
check("9. her table is sound", data_check.day_problems() == [] and data_check.letter_problems() == [], data_check.day_problems() + data_check.letter_problems())
for what, change, word in (("no words for how it lies there", {"found": ""}, "letter.found"), ("no name for what it is", {"item": {"description": "A letter."}}, "letter.item.name"),
                           ("nothing to say of it", {"item": {"name": "a letter"}}, "letter.item.description"), ("a slot nothing fills in it", {"found": "A paper for {who}."}, "{who}"),
                           ("a text nothing reads", {"lost": "It blew away."}, "letter.lost")):
    got = hers_with(**change)
    check(f"...refused: {what}", any(word in p for p in got), got)

finish()
