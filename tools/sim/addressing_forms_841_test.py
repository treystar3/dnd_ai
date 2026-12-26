"""(f841) Addressing's three missed forms, mended in engine/addressing.py for every caller (docs/design/46_blind_play_faults.md, row
H3b; found by six blind plays, docs/play/2026-11-24_blind_six/rc_addressing.md section A). The one test of who a typed line speaks to
missed, for the fight, the party, hiring, the leaving and the people of a scene alike. The line as typed is read first, and the forms
below only when as typed it speaks to no one (addressing.as_typed), so no line read before is read otherwise by them:
- a name called with no comma after a word of greeting, thanks, apology, assent or pause ("Thanks Maren", "Hey Maren, what now?"): only
  when the name is set off after it, and then as the same words with the comma typed are read; after a colon as "Kennard: hold back"
  is; never when another part of the sentence opens on someone else here ("Thanks Raerei, Kennard guard her" is the reader's);
- a role's last word set off by a comma ("Clerk, two rooms" to the guild clerk, "Thank you, Captain."), never alone, never straight
  after a word of the list with no comma, never by a word that fits two people here;
- a line that is a name and nothing more ("Smith.", '"Maren."'): spoken to, with nothing said, which no caller takes for an order or
  a deed.
With them, the player's own part of words said to someone also begins at "now I" ("Thanks, Kennard, now I strike wolf 0").
Held over a battery of every word of the list, names, pairs of names and roles, and continuations, in and out of quotes, and on a
table of literal answers.
Run: python tools/sim/addressing_forms_841_test.py"""
import random
import shutil
import sys
import types
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 1))
simlib.quiet_console()
from engine import addressing, candidates, combat, exits, party
from npc.models import NPC
from scenes.combat_scene import CombatScene

candidates.I.update(exit_shortcut_aside=False, ways_out_shown=False)          # (f1048) the shortcut's own rules are held here with it on duty
bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def got(line, people, others=()):
    return [(a.who, a.said, a.mine) for a in addressing.addressed(line, people, others=others)]


def typed(line, people, others=()):
    return [(a.who, a.said, a.mine) for a in addressing.as_typed(line, people, others=others)]


def who(line, people, others=()):
    return [a.who for a in addressing.addressed(line, people, others=others)]


MAREN = {"maren": ["maren holt", "maren"]}
CREW = {"k": ["kennard holt", "kennard"], "r": ["raerei wynn", "raerei"], "o": ["odly fenn", "odly"]}
TOWN = {"maren": ["the guild contractor", "~guild contractor", "maren holt", "maren"], "smith": ["the smith", "~smith"],
        "clerk": ["the guild clerk", "~guild clerk"], "qm": ["the quartermaster", "~quartermaster"], "g1": ["the guard", "~guard"],
        "cap": ["the watch captain", "~watch captain", "lamrin greenling", "lamrin"]}

# ---- 1. a name with no comma: over a battery, every line read as typed when as typed it speaks to anyone
WORDS = candidates.I["before_a_called_name"]
check("the list holds no negation: 'No Kennard, Raerei!' corrects, it calls no one", not {"no", "nope", "never", "not"} & set(WORDS))
PEOPLE = {"k": ["kennard holt", "kennard"], "r": ["raerei wynn", "raerei"], "maren": ["maren holt", "maren"], "g": ["the guard", "~guard"],
          "s": ["the smith", "~smith"]}
NAMES = ["Kennard", "Raerei", "Maren Holt", "guard", "smith", "Kennard and Raerei"]
SET_OFF = ["", ".", "!", "?", ", what now?", ", take wolf 1", ", I head out the north gate", ", guard me!", ", heal Kennard first"]
COLON = [": hold back", ": take wolf 1!"]
PAIRS = [", Raerei, heal me", ", Raerei is down", ", Raerei heal me", ", Kennard guard her", ": Raerei, heal me", ", held the door, Kennard hold back", ", everyone hold back"]
NOT_SET_OFF = [" for the help", " got hurt", " is down", " healed me", " take wolf 1", "'s sword is here", " and I go", " will help", " saved us"]
NOW_I = ", now I strike wolf 0"
IDS = {"Kennard": {"k"}, "Raerei": {"r"}, "Maren Holt": {"maren"}, "guard": {"g"}, "smith": {"s"}, "Kennard and Raerei": {"k", "r"}}
fails = {"typed": [], "twin": [], "colon": [], "pair": [], "unset": [], "now": []}
n = 0
for w in WORDS:
    word = w[0].upper() + w[1:]
    for name in NAMES:
        for cont in SET_OFF + COLON + PAIRS + NOT_SET_OFF + [NOW_I]:
            for q in ("", '"'):
                line, twin = f"{q}{word} {name}{cont}{q}", f"{q}{word}, {name}{cont}{q}"
                n += 1
                a, t = got(line, PEOPLE), typed(line, PEOPLE)
                if t:                                    # as typed it speaks to someone: that stands, whatever the forms
                    if a != t:
                        fails["typed"].append((line, a, t))
                elif cont in SET_OFF or cont == NOW_I:
                    if a != typed(twin, PEOPLE) or not (a and IDS[name] <= set(a[0][0])):
                        fails["twin"].append((line, a, typed(twin, PEOPLE)))
                elif cont in COLON:                      # as "Kennard: hold back" is read, the word of the list said first
                    plain = typed(f"{name}{cont}", PEOPLE)
                    if not plain or a != [(plain[0][0], f"{w}, {plain[0][1]}", plain[0][2])]:
                        fails["colon"].append((line, a, plain))
                elif cont in PAIRS:                      # two people in one sentence: the reader's
                    if a:
                        fails["pair"].append((line, a))
                elif any(IDS[name] & set(x[0]) for x in a):
                    fails["unset"].append((line, a))
                if cont == NOW_I and not (a and a[0][2] == "I strike wolf 0"):
                    fails["now"].append((line, a))
check(f"a line that as typed speaks to someone reads exactly so ({n} lines)", not fails["typed"], fails["typed"][:5])
check("...else a name set off after a word of the list reads as its twin with the comma typed, said and kept alike", not fails["twin"], fails["twin"][:5])
check("...a name and a colon read as 'Kennard: hold back' is, the word of the list said first", not fails["colon"], fails["colon"][:5])
check("...another part of the sentence opening on someone here leaves it no one's", not fails["pair"], fails["pair"][:5])
check("...a name not set off is no one spoken to", not fails["unset"], fails["unset"][:5])
check("...and with 'now I' after the name the strike is the player's own", not fails["now"], fails["now"][:5])

# ---- the answers, literally: what was read before f841 stands, and what f841 gains
PEOPLE2 = {**CREW, "b": ["bram voss", "bram"], "c": ["the guild clerk", "~guild clerk"], "cap": ["the watch captain", "~watch captain"]}
TABLE = [("Look Kennard: hold back!", [(("k",), "hold back", "")]), ("Look Raerei: heal me", [(("r",), "heal me", "")]),
         ("Thanks Kennard, Raerei, heal me", [(("r",), "thanks kennard, heal me", "")]), ("Sorry Kennard, Raerei, heal him", [(("r",), "sorry kennard, heal him", "")]),
         ("Thanks Bram, Odly!", [(("o",), "thanks bram", "")]), ("Thanks clerk, Bram, what now?", [(("b",), "thanks clerk, what now?", "")]),
         ("Hey clerk, Raerei, heal me", [(("r",), "hey clerk, heal me", "")]),
         ("Thanks Kennard, guard me", [(("k",), "thanks, guard me", "")]), ("Okay Kennard, guard me", [(("k",), "okay, guard me", "")]),
         ("Please Raerei, heal me", [(("r",), "please, heal me", "")]), ("Hold on Raerei, heal me!", [(("r",), "hold on, heal me!", "")]),
         ("Wait Raerei, heal Kennard first", [(("r",), "wait, heal kennard first", "")]), ("Thanks Kennard. Guard me!", [(("k",), "thanks", "")]),
         ("Ok Bram, wait here", [(("b",), "ok, wait here", "")]), ("Thanks Bram!", [(("b",), "thanks", "")]), ("Hey Bram?", [(("b",), "hey", "")]),
         ("Hey clerk, two rooms", [(("c",), "hey, two rooms", "")]), ("Thank you, Captain.", [(("cap",), "thank you", "")]),
         ("Kennard, take wolf 1, now I strike wolf 0", [(("k",), "take wolf 1", "I strike wolf 0")]), ("Bram, now I search the cart", [(("b",), "", "I search the cart")]),
         ("Hey Kennard: hold back", [(("k",), "hey, hold back", "")]), ("Thanks Kennard. Raerei, heal me", [(("r",), "heal me", "")]),
         ("Thanks Raerei, Kennard guard her", []), ("Thanks Odly, held the door, Bram hold back here", []), ("Hey Maren what now", [])]
for line, want in TABLE:
    check(f"read as it must be: {line!r}", got(line, PEOPLE2) == want, got(line, PEOPLE2))

for line, people, want, said in (("Thanks Maren", MAREN, ("maren",), "thanks"), ("Sorry Maren", MAREN, ("maren",), "sorry"),
                                 ("Thank you Maren", MAREN, ("maren",), "thank you"), ("Hey Maren, what now?", MAREN, ("maren",), "hey, what now?"),
                                 ("Well Maren, what now?", MAREN, ("maren",), "well, what now?"), ("Ok Maren, lead the way", MAREN, ("maren",), "ok, lead the way"),
                                 ("Hey Odly, take wolf 1", CREW, ("o",), "hey, take wolf 1"), ("Good morning Lamrin", TOWN, ("cap",), "good morning"),
                                 ("Morning smith!", TOWN, ("smith",), "morning"), ("Yes Raerei.", CREW, ("r",), "yes"),
                                 ("Thanks Kennard and Raerei", CREW, ("k", "r"), "thanks"), ('"Sorry Odly, my mistake."', CREW, ("o",), "sorry, my mistake."),
                                 ('"Hey Maren, what now?"', TOWN, ("maren",), "hey, what now?")):
    g = got(line, people)
    check(f"a name set off after a word of the list is spoken to: {line!r}", [x[0] for x in g] == [want] and g[0][1].rstrip(".!") == said.rstrip(".!"), g)

# ---- what must stay nobody's, or as it was
STAY = [("I ignore Maren and step up to the smith", TOWN), ("behind Kennard's shield", CREW), ("Raerei is down", CREW), ("I heal Kennard", CREW),
        ("Guard the gate", TOWN), ("I toss Maren the rope", MAREN), ("Yes Maren is right", MAREN), ("Well Maren says we should wait", MAREN),
        ("Ok Maren and I will go", MAREN), ("Sorry Maren is hurt", MAREN), ("Please guard the gate", TOWN), ("Hey guard the gate", TOWN),
        ("Thanks to Maren, we lived.", MAREN), ("Morning guard changes at dawn", TOWN), ("So Kennard's shield held", CREW),
        ("Oh Raerei has the rope", CREW), ("clerk the papers", TOWN), ("Clerk the papers for me", TOWN), ("Sorry Maren got hurt", MAREN),
        ("Thanks Maren saved us", MAREN), ("Please Maren will help", MAREN), ("Thanks Maren for the help", MAREN), ("Hey Maren what now", MAREN),
        ("Sorry Kennard got hurt", CREW), ("Thanks Raerei for the heal", CREW), ("Thanks Raerei healed me", CREW),
        ("I stand my ground behind Kennard's shield and wait for the centaur to come to us.", CREW), ("I duck behind Raerei and hold my ground.", CREW),
        ("I shove Odly aside and take the wolf myself.", CREW), ("Raerei is hurt and Kennard is tiring.", CREW), ("Kennard is guarding Raerei.", CREW),
        ("Raerei is down, so I take wolf 1 myself.", CREW), ("I wonder aloud whether the guard saw anything", TOWN),
        ("I talk to the guard about the road", TOWN), ("I step in front of Raerei and smash the ogre with Guard Breaker.", CREW)]
for line, people in STAY:
    check(f"spoken of, not to: {line!r}", who(line, people) == [], got(line, people))
for line, people, want in (("No Kennard, Raerei!", CREW, [(("r",), "no kennard", "")]), ("No Raerei, hold back", CREW, []),
                           ("Bram. Smith!", {"b": ["bram voss", "bram"], **TOWN}, []),
                           ("Kennard! Raerei, heal me", CREW, [(("r",), "heal me", "")]),
                           ("Smith. Show me your best blade.", TOWN, [(("smith",), "show me your best blade.", "")])):
    check(f"a negation calls no one, and a name alone before more is as it was: {line!r}", got(line, people) == want, got(line, people))
check("'I turn away from Maren and ask the smith what a sword costs' is the smith's alone",
      who("I turn away from Maren and ask the smith what a sword costs", TOWN) == [("smith",)])
WOLF = {"w": ["wolf"], **CREW}
for line in ("Wolf 1 is on me", "Thanks Wolf 1 is down", "Hey wolf 1, bites", "Wolf 1.", "Thanks wolf 1!"):
    check(f"a foe named like a companion is not the companion: {line!r}", who(line, WOLF, others=["Wolf 0", "Wolf 1"]) == [], got(line, WOLF, others=["Wolf 0", "Wolf 1"]))

# ---- 2. a role's last word, set off by a comma (the game's own roles of two words, data/world/roles.yaml)
for line, want in (("Clerk, two rooms", ("clerk",)), ('"Clerk, two rooms for the night."', ("clerk",)), ("Captain, a word?", ("cap",)),
                   ("Hey clerk, where do I sign?", ("clerk",)), ("Hey, clerk, where do I sign?", ("clerk",)), ("Contractor, a word", ("maren",)),
                   ("Two rooms, clerk.", ("clerk",)), ('"Thank you, Captain."', ("cap",)), ("Watch, captain!", ("cap",)),
                   ("That's exactly why I'm asking, Captain.", ("cap",))):
    check(f"a role is called by its last word set off by a comma: {line!r}", who(line, TOWN) == [want], got(line, TOWN))
T3 = ('"That\'s exactly why I\'m asking, Captain. Livestock going missing is the guild\'s wolf job, and I\'d rather know where they come from '
      'than wander blind. Ten minutes on the tower and I\'ll hand you what I see: tracks, dens, anything that helps your watch."',
      '"Thank you, Captain." I climb the tower and study the Greywood edge for tracks and dens.')
for line in T3:
    check(f"the third play's lines to the captain are his: {line[:40]!r}", who(line, TOWN)[:1] == [("cap",)], got(line, TOWN))
for line in ("Clerk!", "Clerk.", "Captain.", "Thanks captain", "Please clerk", "clerk the papers"):
    check(f"...never alone, nor straight after a word of the list: {line!r}", who(line, TOWN) == [], got(line, TOWN))
ROLES = {"rg": ["the royal guard", "~royal guard"], "wc": ["the watch captain", "~watch captain"], "gm": ["the guild master", "~guild master"],
         "cm": ["the caravan master", "~caravan master"], "wp": ["the water priest", "~water priest"], "ew": ["the elven warden", "~elven warden"],
         "ok": ["the orchard keeper", "~orchard keeper"], "gc": ["the guild clerk", "~guild clerk"]}
for line, want in (("Well met, warden.", [("ew",)]), ("Thank you, keeper.", [("ok",)]), ("Two rooms, clerk.", [("gc",)]), ("Thanks, captain!", [("wc",)]),
                   ("Thank you, priest.", [("wp",)]), ("Thank you, master.", []), ("I'll take the first watch.", []), ("Hand me the rope, keeper", [("ok",)])):
    check(f"the game's roles: {line!r}", who(line, ROLES) == want, got(line, ROLES))
check("...a last word two roles share is no one's: the guild master and the caravan master, 'master'", who("Master, a word", ROLES) == [])
check("...and a priest whole beside a water priest is the one called 'priest'",
      who("Thank you, priest.", {**ROLES, "p": ["the priest", "~priest"]}) == [("p",)])
check("...the role whole is as before: 'Guild clerk, two rooms'", who("Guild clerk, two rooms", TOWN) == [("clerk",)])
TWO = {"a": ["the guild clerk", "~guild clerk"], "b": ["the town clerk", "~town clerk"]}
check("two people whose roles share a last word: neither is called by it", who("Clerk, two rooms", TWO) == [] and who("Hey clerk, two rooms", TWO) == [])
check("...each is by its role whole", who("Town clerk, two rooms", TWO) == [("b",)] and who("Guild clerk, two rooms", TWO) == [("a",)])
GUARDS = {"g": ["the guard", "~guard"], "rg": ["the royal guard", "~royal guard"]}
check("a last word that is another's whole role calls only that one: 'Guard, open up' is the guard's", who("Guard, open up", GUARDS) == [("g",)])
check("Maren's last word is no call when another contractor stands here",
      who("Contractor, a word", {**TOWN, "c2": ["the guild contractor", "~guild contractor"]}) == [])

# ---- the mark: a line read only through f841's forms says so, once, for the callers that give orders
r = addressing.addressed("Thanks Kennard, guard me", CREW)
check("(f841) a reading is a Reading, marked by_forms when read only through f841's forms",
      isinstance(r, addressing.Reading) and r.by_forms is True, (type(r), r.by_forms))
check("...and a line read as typed is not marked", addressing.addressed("Kennard, guard me", CREW).by_forms is False
      and addressing.addressed("Thanks, Kennard, you guarded me well", CREW).by_forms is False)
check("...nor a line read by no one", addressing.addressed("I look around", CREW).by_forms is False)
for line, opened in (("Thanks Raerei, that heal saved me", "that heal saved me"), ("Sorry Kennard, for not covering you", "for not covering you"),
                     ("Hold on Raerei, heal me!", "heal me!"), ("Thanks Kennard, guard me", "guard me"), ("Thanks Kennard", ""), ("Kennard!", "")):
    r = addressing.addressed(line, CREW)
    check(f"...the words said with the list's opening word set aside (opened): {line!r} opens on {opened!r}",
          r.by_forms and [addressing.opened(a.said) for a in r] == [opened], [addressing.opened(a.said) for a in r])

# ---- 3. a line that is a name and nothing more
for line, people, want in (("Smith.", TOWN, ("smith",)), ("Quartermaster,", TOWN, ("qm",)), ("Maren.", MAREN, ("maren",)), ('"Smith."', TOWN, ("smith",)),
                           ("Maren", MAREN, ("maren",)), ("Kennard!", CREW, ("k",)), ('"Raerei"', CREW, ("r",)), ("Kennard and Raerei!", CREW, ("k", "r"))):
    check(f"a name alone speaks to them, with nothing said: {line!r}", got(line, people) == [(want, "", "")], got(line, people))
check("a greeting and a name as the whole line is its twin: 'Hey Maren.' is 'Hey, Maren.'", got("Hey Maren.", MAREN) == got("Hey, Maren.", MAREN) == [(("maren",), "hey", "")])
check("a group word alone is no name: 'Everyone!'", who("Everyone!", CREW) == [])

# ---- through the real callers: the fight
world = simlib.campaign("addressing_forms_841_fight", cls="warrior", seed=3).scene.world
ch, _ = simlib.make_character("warrior", random.Random(2))


def fight():
    me = combat.fighter_from_character(ch)
    allies = [party.fighter({"id": hid, "name": name, "role": role, "level": 3}) for hid, name, role in (("k", "Kennard Holt", "fighter"), ("r", "Raerei Wynn", "priest"))]
    wolves = [combat.fighter_from_creature(world.bestiary["wolf"], 3, "normal", f"wolf{i}", f"Wolf {i}", "engaged") for i in range(2)]
    f = combat.Combat(fighters=[me] + allies + wolves, place="x", conditions=[])
    f.round = 2
    s = CombatScene.__new__(CombatScene)
    s.fight = f
    return s, allies


sc, (kennard, raerei) = fight()


def orders(line):
    return [([a.name.split()[0] for a in o[0]], o[1], o[2]) for o in sc.orders_in(line)]


check("the fight: an order after a greeting, the name set off, is given ('Hey Kennard, take wolf 1')", orders("Hey Kennard, take wolf 1") == [(["Kennard"], "focus", "wolf1")],
      orders("Hey Kennard, take wolf 1"))
check("...and 'Kennard guard me' as before", orders("Kennard guard me") == [(["Kennard"], "guard", "")])
for line, want in (("Look Kennard: hold back!", [(["Kennard"], "hold", "")]), ("Look Raerei: heal me", [(["Raerei"], "heal", "")]),
                   ("Thanks Kennard, Raerei, heal me", [(["Raerei"], "heal", "")]), ("Sorry Kennard, Raerei, heal him", [(["Raerei"], "heal", kennard.id)]),
                   ("Thanks Kennard, guard me", [(["Kennard"], "guard", "")]), ("Thanks Kennard. Guard me!", [(["Kennard"], "guard", "")]),
                   ("Thanks Raerei, Kennard guard her", []), ("Hey Kennard: hold back", [(["Kennard"], "hold", "")])):
    check(f"the fight's orders: {line!r}", orders(line) == want, orders(line))
for line in ("Thanks Kennard", "Thanks Raerei!", "Thanks Raerei for the heal", "Thanks Raerei healed me", "Sorry Kennard got hurt, Raerei heal him", "Kennard!"):
    check(f"the fight: no order is given: {line!r}", orders(line) == [], orders(line))
check("...'Thanks Kennard' is said to him", [a.who for a in addressing.addressed("Thanks Kennard", sc.addressees([kennard, raerei]))] == [(kennard.id,)])
check("...a companion's name alone leaves the player no act of their own", sc.own_part("Kennard!", [kennard]) == "")
for line in ("Thanks Kennard, now I strike wolf 0", "Thanks, Kennard, now I strike wolf 0", "Kennard, now I strike wolf 0"):
    check(f"the fight: the player's strike after 'now I' is theirs, and no order: {line!r}",
          orders(line) == [] and sc.own_part(line, [kennard, raerei]) == "I strike wolf 0", (orders(line), sc.own_part(line, [kennard, raerei])))


def turned_in_fight(line):
    s, allies = fight()
    seen = []
    s.interpret = lambda text: seen.append(("read", text)) or "INTENT"
    s.act = lambda intent, text, who="": seen.append(("act", text))
    s.ws = types.SimpleNamespace(store=types.SimpleNamespace(save_combat=lambda x: None), combat=None)
    s.give_orders = lambda who_, kind, target: seen.append(("order", [a.name.split()[0] for a in who_], kind, target)) or True
    s.turn(line)
    return seen


# (f841) a thanks or apology whose words name what a companion did gives no order: only an order its word opens
for line in ("Thanks Raerei, that heal saved me", "Thanks Kennard, you guarded me well", "Thanks Kennard, nice guarding", "Cheers Kennard, good cover",
             "Sorry Kennard, for not covering you", "Thanks Raerei, for the heal", "Thanks Kennard, for guarding me",
             "Sorry Kennard, took the hit for me, I attack wolf 1", "Sorry Raerei, you should fall back"):
    check(f"(f841) no order is given: {line!r}", orders(line) == [], orders(line))
for line, want in (("Thanks Kennard, guard me", [(["Kennard"], "guard", "")]), ("Thanks Raerei, heal me", [(["Raerei"], "heal", "")]),
                   ("Thanks Kennard, fall back now", [(["Kennard"], "back", "")])):
    check(f"(f841) ...and an order its word opens is given: {line!r}", orders(line) == want, orders(line))
for line in ("Thanks, Kennard, you guarded me well", "Thanks, Raerei, that heal saved me", "Sorry, Kennard, for not covering you"):
    check(f"(f841) the twin with the comma typed is read as typed, as before f841, untouched by the forms: {line!r}",
          addressing.addressed(line, CREW).by_forms is False and got(line, CREW) == typed(line, CREW), got(line, CREW))
for line in ("Sorry Kennard got hurt, Raerei heal him", "Thanks Raerei for the heal", "Thanks Kennard, now I strike wolf 0",
             "Thanks Raerei, that heal saved me", "Thanks Kennard, you guarded me well", "Thanks Kennard, nice guarding", "Cheers Kennard, good cover",
             "Sorry Kennard, for not covering you", "Thanks Raerei, for the heal", "Thanks Kennard, for guarding me"):
    check(f"the fight's turn: no companion is told anything, and the reader reads the whole line: {line!r}",
          turned_in_fight(line) == [("read", line), ("act", line)], turned_in_fight(line))

# ---- out of a fight: the party, the hire's talk, the leaving, the people of a scene
g = simlib.campaign("addressing_forms_841", cls="warrior", seed=3, location="trading_square")
ws = g.scene
ws.player.party = [{"id": "h0", "name": "Bram Voss", "role": "fighter", "level": 3, "permanent": True, "active": True},
                   {"id": "h1", "name": "Odly Fenn", "role": "scout", "level": 3, "permanent": True, "active": True}]
meant = lambda target, line: None if ws.members_meant(target, line) is None else [m["id"] for m in ws.members_meant(target, line)]
check("the party: an order to one member, the name set off after a greeting, is theirs ('Hey Bram, hold back here')", meant("", "Hey Bram, hold back here") == ["h0"])
check("...a member's name alone opens on no order: the order is the party's, as before f841", meant("", "Odly.") is None)
check("...one only spoken of leaves the order the party's ('Well Bram says we hold here')", meant("", "Well Bram says we hold here") is None)
check("...'Thanks Odly held the door, Bram hold back here' speaks to no one: Odly is not held, and the reading's Bram is",
      meant("", "Thanks Odly held the door, Bram hold back here") is None and meant("Bram", "Thanks Odly held the door, Bram hold back here") == ["h0"],
      (meant("", "Thanks Odly held the door, Bram hold back here"), meant("Bram", "Thanks Odly held the door, Bram hold back here")))
check("...'Sorry Odly got hurt, everyone hold here' is everyone's", meant("", "Sorry Odly got hurt, everyone hold here") is None)
for line, want in (("Look Bram: wait here", ["h0"]), ("Thanks Bram, Odly!", ["h1"]), ("Ok Bram, wait here", ["h0"]),
                   ("Thanks Odly, held the door, Bram hold back here", None), ("Okay Bram, wait here", ["h0"]), ("Okay Bram, hold back here", ["h0"]),
                   ("Thanks Bram, we hold here", None), ("Ok Bram, we all wait here", None), ("Okay Bram, hold here", None)):
    check(f"the party's orders: {line!r}", meant("", line) == want, meant("", line))
ws.combat, ws._hire_last = None, None
hire = lambda line: (ws.hire_wants_talk(line) or {}).get("id")
check("the hire's talk: a hire spoken to with the name set off ('Thanks Bram, that was close')", hire("Thanks Bram, that was close") == "h0")
check("...a name alone is talked to, as before", hire("Bram.") == "h0")
check("...'Look Bram: the cart' is Bram's, as before f841", hire("Look Bram: the cart") == "h0", hire("Look Bram: the cart"))
for line in ("Yes Bram is right, I go north", "Thanks Bram. I search the cart.", "Sorry Bram, now I search the cart", "Sorry Bram got hurt back there",
             "Thanks Bram for the rope"):
    check(f"...not talked to: {line!r}", hire(line) is None, hire(line))
ws.player.party = [{"id": "h2", "name": "Aldo Brenn", "role": "priest", "level": 3, "permanent": True, "active": True}]
check("(f841) the hire's talk: a thanks that names a tending is no ask to tend: the reader reads it, as before f841",
      hire("Thanks Aldo, that heal saved me") is None, hire("Thanks Aldo, that heal saved me"))
check("...and one whose words open on the ask is talk with the hire, the tending asked", hire("Thanks Aldo, heal me") == "h2")
ws.player.party = []

hollis = NPC(id="hollis", name="Hollis Penn", people="human", role="guard", location="trading_square", traits=[])
garran = NPC(id="garran", name="Garran Holt", people="human", role="smith", location="trading_square", traits=[])
clerk = NPC(id="ida", name="Ida Marrow", people="human", role="guild_clerk", location="trading_square", traits=[])
ws.present = [hollis, garran, clerk]
simlib.view(hollis, ws.acting).name_known = True                  # the scene's own character knows Hollis by name, not Garran
top = ws.here_top()
check("(the line, read whole, is a way out north)", exits.match(world, top, "Thanks Hollis, good word on the north road")[0] is not None)
# (f841) the leaving keeps every line it took before, and takes no line it did not: a line said to someone only by f841's forms is
# read whole, as it was, whatever part of it is the player's own
QUESTIONS = ("Hey Hollis, I take the north gate, is that safe?", "Bye Hollis, I head out the north gate, right?", "Thanks guard, I head out the north gate, ok?",
             "Morning Hollis, I head out the north gate, what do you say?", "Thanks Hollis, I'll take the north gate, which fork is safe?")
for line in ("Thanks Hollis, good word on the north road", "Thanks Hollis, now we head out the north gate", "Farewell Hollis, we leave by the north gate",
             "Thanks Hollis, off to the north gate", "Bye guard, north gate for me", "Bye Hollis, heading out the north gate",
             "Cheers Hollis, off through the north gate", "Thanks Hollis, north gate it is", "Well Hollis, I'm heading out the north gate", "Hollis.",
             "Thanks Hollis, I head out the north gate", "Thanks guard, now I head out the north gate") + QUESTIONS:
    check(f"the leaving reads it whole, as before f841: {line!r}", ws.own_deeds(line) == line, ws.own_deeds(line))
check("...a line read as typed keeps the player's own part, 'now I' among them: 'Thanks, guard, now I head out the north gate'",
      ws.own_deeds("Thanks, guard, now I head out the north gate") == "I head out the north gate")
check("...a line that thanks with no name set off is read whole, as before: 'Thanks Hollis for the word on the north road'",
      ws.own_deeds("Thanks Hollis for the word on the north road") == "Thanks Hollis for the word on the north road")

# (f841) through the real turn, each line on a fresh save: the leaving takes each line it took before f841, and does with it what it did
# then (on this seed a fork in the north road is asked, or a road event stops the walk on the road); a hire's talk read only through
# f841's forms is taken after every rule that took lines before


def through_turn(n, line, hire=False, hunt=False):
    gg = simlib.campaign(f"addressing_forms_841_turn{n}", cls="warrior", seed=3, location="trading_square")
    w = gg.scene
    h = NPC(id="hollis", name="Hollis Penn", people="human", role="guard", location="trading_square", traits=[])
    w.present = [h]
    w.refresh_present = lambda assign=True: None
    simlib.view(h, w.acting).name_known = True
    if hunt:
        from engine import mentor as _mentor
        w.player.mentor.pop("never", None)
        _mentor.set_stage(w.player, "hunt")
        w.mentor_talk = lambda text, who="": None
    if hire:
        w.player.party = [{"id": "h0", "name": "Bram Voss", "role": "fighter", "level": 3, "permanent": True, "people": "human", "said": []}]
        w.player.party_mode = "with"
        w.hire_talk = lambda m, t: None
    w._hire_last = None
    took = []
    real = w.took
    w.took = lambda text, by: (took.append(by), real(text, by))[1]
    w.play(line)
    took = took or ["interpret"]                       # (the reader's line: no intercept took it)
    asked = (w.store.load_question() or {}).get("kind")
    where = "fork" if asked == "fork" and w.player.location == "trading_square" else ("road" if w.player.location.startswith("road_") else w.player.location)
    gg.close()
    shutil.rmtree(simlib.saves_path(f"addressing_forms_841_turn{n}"), ignore_errors=True)
    return took[-1:], where


for n, (line, hire, want) in enumerate((("Thanks Hollis, now we head out the north gate", False, (["exit"], "fork")),
                                       ("Farewell Hollis, we leave by the north gate", False, (["exit"], "road")),
                                       ("Thanks Hollis, off to the north gate", False, (["exit"], "fork")),
                                       ("Bye guard, north gate for me", False, (["exit"], "road")),
                                       ("Thanks Hollis, I head out the north gate", False, (["exit"], "fork")),
                                       ("Thanks Bram, off to the north gate", True, (["exit"], "fork")),
                                       ("Bye Bram, heading out the north gate", True, (["exit"], "fork")),
                                       ("Thanks Bram, that was close", True, (["hire_late"], "trading_square")))
                                      + tuple((q, False, (["interpret"], "trading_square")) for q in QUESTIONS)):
    got_ = through_turn(n, line, hire)
    check(f"(f841) through the turn, as before f841 unless it was the reader's and a late entry takes it: {line!r} is {want[0][0]}'s ({want[1]})",
          got_ == want, got_)
for n, line, who_ in ((20, "Thanks Bram, let's go", "hire_late"), (21, "Okay Bram, let's go to the Greywood", "interpret")):
    got_ = through_turn(n, line, hire=True, hunt=True)
    check(f"(f865) on the hunt, said to the hire only by the forms, no door of hers sets out: the hire's late door or the reader takes it, and no one walks: {line!r}",
          got_ == ([who_], "trading_square"), got_)

from llm.contracts import ActionIntent
ws.player.party = [{"id": "h0", "name": "Bram Voss", "role": "fighter", "level": 3, "permanent": True}]
ws.partner, ws.last_spoken = None, None


def turned(line):
    found = addressing.addressed(line, ws.addressees_here())          # (f887) the forms as the reader of who is spoken to reads them; to_the_named is gone
    return found[0].who[0] if found else "hire:h0"


check("the people of a scene: a townsperson called by their role's last word gets the talk ('Clerk, two rooms for the night')",
      turned("Clerk, two rooms for the night.") == "ida", turned("Clerk, two rooms for the night."))
check("...and one called by name alone", turned("Hollis.") == "hollis")
check("...and one thanked, the name set off", turned("Thanks Hollis") == "hollis")

# ---- the acting character's knowledge, read by id: a second record made the scene's acting one (a lone character under another id,
# so not doc 45's rule 8 case; addressed is pure and stores nothing)
first_rec = ws.player
second_rec = simlib.copy_for_guest(first_rec, "second")
ws.store.save_player(second_rec, second_rec.character.id)  # (c335) Keep the two speakers' records separate.
ws.player = second_rec
check("(the scene's acting character is now the second record, by id)", ws.acting == "second")
simlib.view(garran, "second").name_known = True                   # the second knows Garran by name, not Hollis
check("for the second record, the talk goes by its knowledge", turned("Thanks Garran") == "garran" and turned("Thanks Hollis") == "hire:h0", (turned("Thanks Garran"), turned("Thanks Hollis")))
check("...and what each knows is as it was", simlib.view(hollis, "player").name_known and not simlib.view(hollis, "second").name_known
      and simlib.view(garran, "second").name_known and not simlib.view(garran, "player").name_known)
ws.player = first_rec
check("(the first record acts again, and reads with its own knowledge)", ws.acting != "second" and turned("Thanks Garran") == "hire:h0"
      and turned("Thanks Hollis") == "hollis")

g.close()
for name in ("addressing_forms_841", "addressing_forms_841_fight"):
    shutil.rmtree(simlib.saves_path(name), ignore_errors=True)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
