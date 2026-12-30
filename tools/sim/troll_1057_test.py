"""(f1057) The set fight that waits on a word (docs/design/87 f1057, the fight's own half). Someone beside the characters takes the beast's
blow, then has it held, and cannot swing with them so close: a word that they are clear, and they end it before the beast acts; with no
word they shove them clear and end it all the same. Played first on a ferryman and a bear of the test's own, the
fight rebuilt from its row after every round, then on Maren and her troll in the scene. Held:
1. the first round: the beast's blow lands on the ferryman alone, about two fifths of his health, a recorded blow; no word is waited on;
2. the second: he has it held, his line for it is told, and from then on the fight waits on a word (Combat.waits_on_word), which no
   other fight does, nor this one once he has struck or is down;
3. the word (Combat.mentor_clear) given in round three ends it before the bear acts, in one real, recorded blow, under the line for a
   word; it is on the fight's row, so a fight resumed still has it;
4. an order to attack is no word of itself: said to one who waits it is theirs to answer (10);
5. no word: he holds it for as many rounds more as the data says (troll_combat waits), his line told each round, then strikes under
   the other line; the number is read from the data;
6. what is no word costs nothing here: an order to guard, to hold back or to fall back leaves him holding it, and brings the strike no
   nearer than the round does;
7. he never dies of it, and no blow lands on anyone else;
8. the row: an ordinary fight writes the row it wrote; a troll fight saved before this plays on;
9. held, the beast is on him alone and has no turn: one who steps away is struck by nobody, and stepping out of its reach is the word too,
   either's of two, as long as nothing else is on them; with nobody where it is when he takes hold of it, he waits for no word;
10. her fight in the scene, from her data: she fights, then she waits, and is told so when she answers; only then is a reply asked whether the
   line is the word; one that is not costs no round, one that is plays the round at once, she strikes in it, and the character stands on
   their guard; an order to her to attack is hers to answer like any other line, and running from the troll is getting out of her way;
   a bare command read as nothing in particular is not said to her; with no word she shoves them clear; the data is checked at startup.
Run: python tools/sim/troll_1057_test.py"""
import io
import json
import random
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 1057)
simlib.install(stub)
CHOICE = [{"kind": "defend"}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))
stub.a_Narration = lambda u, k: {"text": "The fight goes on."}
SHOWN = simlib.quiet_console()
from engine import battlefield as bf                                                                 # noqa: E402
from engine import combat, data_check, facts, mentor, streams                                        # noqa: E402
from services.fight import FightService                                                              # noqa: E402
sys.stdout = io.StringIO()                                # the stand-in's own prints

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


C = mentor.M["troll_combat"]
WAITS = C.get("waits", 0)
HURT, HELD, CLEAR, SHOVE = "Odo takes the bear's blow.", "Odo has the bear held.", "Odo's axe comes round.", "Odo shoves you clear and swings."
LINES = {"mentor_hurt_line": HURT, "mentor_guard_line": HELD, "mentor_strike_line": CLEAR, "mentor_shove_line": SHOVE}
streams.begin(8, 1, "I fight.")


def fighter(fid, side, hp=1000, dmg=12, name=None, **kw):
    attrs = {a: 12 for a in combat.ATTRIBUTES}
    return combat.Fighter(id=fid, name=name or fid, side=side, level=5, attrs=attrs, hp=hp, max_hp=hp, stamina=10 ** 4, max_stamina=10 ** 4,
                          mana=10 ** 4, max_mana=10 ** 4, weapon_damage=dmg, weapon_attrs=["strength"], hold=2, **kw)


def put(f, field, value):
    """A field of the fight set, where the fight has it."""
    if field in type(f).model_fields:
        setattr(f, field, value)


def waiting(f):
    return getattr(f, "waits_on_word", None)


def bear_fight(*names):
    """The set fight, with a ferryman and a bear: the characters, the bear at them, and the ferryman beside them."""
    people = [fighter("player" if not i else f"p{i + 1}", "player", name=n) for i, n in enumerate(names or ("Tamsin Reed",))]
    odo, bear = fighter("odo1057", "ally", dmg=5000, name="Odo Marr", ally_role="mentor"), fighter("e1", "enemy", hp=800, dmg=30, name="the bear")
    f = combat.Combat(fighters=[*people, bear], players=[p.id for p in people], record=True, serial="tr", mentor=True, mentor_troll=True,
                      floor_holder=odo.id, mentor_ally=odo)
    combat.ensure_field(f)
    f.opened = bear.always_miss = True
    combat.enters(f, odo)
    bf.engage(f, odo, bear)
    for field, line in LINES.items():
        put(f, field, line)
    return f


def rebuilt(f):
    back, _c, why = FightService.resume(FightService.row(f, "bear"))
    assert back is not None, why
    return back


def played(f, rounds=1, seed=3):
    """The end of that many rounds, the fight rebuilt from its row after each: the fight, and of the last round the story and the facts."""
    for i in range(rounds):
        f.story, f.log, n = [], [], f.fact_seq
        combat.finish_round(f, random.Random(seed + f.round))
        told, made = list(f.story), facts.since(f, n)
        f = rebuilt(f)
    return f, told, made


def by(made, fid, kind="blow"):
    return [x for x in made if x.kind == kind and x.by == fid]


def struck(f, told, made, line) -> bool:
    """He has ended it, under this line and no other: one real blow, before the bear did anything."""
    mine = by(made, "odo1057")
    return (f.over == "victory" and f.mentor_struck and len(mine) == 1 and mine[0].result in ("hit", "crit") and -mine[0].figures["hp"] >= 800
            and not [x for x in made if x.by == "e1"] and [s for s in told if s in LINES.values()] == [line])


# ---- 1 and 2. the blow, then the hold
f = bear_fight("Tamsin Reed", "Oswin Hale")
check("(before the first round nothing is waited on)", waiting(f) is False, waiting(f))
f, told, made = played(f)
odo, hits = f.mentor_ally, [x for x in by(made, "e1") if x.result != "miss"]
check("1. the bear's blow lands on the ferryman alone, about two fifths of his health, recorded", 0.5 * odo.max_hp < odo.hp < 0.7 * odo.max_hp
      and [x.on for x in hits] == [odo.id] and any(s.startswith(HURT) and "[h" in s for s in told) and all(p.hp == p.max_hp for p in f.player_fighters()), (odo.hp, hits, told))
check("...and no word is waited on yet", waiting(f) is False and HELD not in told, (waiting(f), told))
hurt = odo.hp
f, told, made = played(f)
check("2. the next round he has it held, and says so", HELD in told and not any(HURT in s for s in told) and not by(made, "odo1057"), told)
check("...from then on the fight waits on a word, resumed from its row or not", waiting(f) is True and f.enemies(), waiting(f))
bear = f.get("e1")
check("...the bear is on him and on nobody else, and has no turn", list(bear.engaged_with) == ["odo1057"] and not any("e1" in p.engaged_with for p in f.player_fighters())
      and not combat.takes_turn(f, bear), (bear.engaged_with, [p.engaged_with for p in f.player_fighters()]))
check("...which an ordinary fight never does", waiting(combat.Combat(fighters=[fighter("player", "player"), fighter("e1", "enemy")])) is False)
f.mentor_ally.hp = 0
check("...nor this one with him down", waiting(f) is False, waiting(f))
down, told, made = played(f)
check("...and down he strikes no one", not down.mentor_struck and not by(made, "odo1057") and not set(told) & set(LINES.values()), told)

# ---- 3. the word
f, _, _ = played(bear_fight(), 2)
put(f, "mentor_clear", ["player"])
f = rebuilt(f)
check("3. the word is on the fight's row", getattr(f, "mentor_clear", None) == ["player"])
f, told, made = played(f)
check("...given in round three it ends the fight before the bear acts: one real blow, under the line for a word", struck(f, told, made, CLEAR) and f.round == 4,
      (f.over, told, made))
check("...and nothing is waited on once he has struck", waiting(f) is False, waiting(f))

# ---- 4. an order given before he had it held is no word
f = bear_fight()
combat.give_order(f, f.mentor_ally, "focus", "e1", by="player")
f, told, made = played(f, 3)
check("4. an order to attack from before he had it held is no word: he holds it, and waits", HELD in told and waiting(f) is True and not by(made, "odo1057"), told)

# ---- 5. no word
for waits in (WAITS, 1):
    C["waits"] = waits
    f, _, _ = played(bear_fight(), 2)
    kept = []
    while len(kept) < 6 and not f.over:
        f, told, made = played(f)
        kept.append(HELD in told and waiting(f) is True and not by(made, "odo1057"))
    check(f"5. no word: he holds it {waits} rounds more, saying so in each, then strikes under the other line", waits > 0 and kept == [True] * waits + [False]
          and struck(f, told, made, SHOVE), (kept, told, f.over))
C["waits"] = WAITS

# ---- 6. what is no word
for kind in ("focus", "guard", "hold", "back", "heal"):
    f, _, _ = played(bear_fight(), 2)
    at, tied = f.mentor_ally.zone_id, list(f.mentor_ally.engaged_with)
    was = (f.round, f.mentor_stalls, f.mentor_ally.hp)
    combat.give_order(f, f.mentor_ally, kind, "e1" if kind == "focus" else "", by="player")
    check(f"6. an order to {kind} is no word and costs nothing: he has the bear held where he stood", waiting(f) is True
          and (f.round, f.mentor_stalls, f.mentor_ally.hp) == was and (f.mentor_ally.zone_id, list(f.mentor_ally.engaged_with)) == (at, tied) and tied,
          (waiting(f), f.mentor_ally.order, f.mentor_ally.engaged_with, tied))
    f, told, made = played(f)
    check("...and he holds it still when the round ends", HELD in told and waiting(f) is True and not by(made, "odo1057"), told)

# ---- 7. he never dies of it
for seed in range(40):
    f, low, others = bear_fight("Tamsin Reed", "Oswin Hale"), [], []
    while not f.over and f.round < 12:
        f, told, made = played(f, seed=seed)
        low.append(f.mentor_ally.hp)
        others += [x for x in made if x.kind == "blow" and x.by == "e1" and x.on != "odo1057" and x.result != "miss"]
    if f.over != "victory" or min(low) != low[0] or others:
        check(f"7. he takes one blow and never falls, and no one else is hit (seed {seed})", False, (f.over, low, others))
        break
else:
    check("7. over forty fights he takes one blow and never falls, and no one else is hit", True)

# ---- 8. the row
plain = combat.Combat(fighters=[fighter("player", "player"), fighter("e1", "enemy")])
row = json.loads(FightService.row(plain, "wolf"))["fight"]
check("8. an ordinary fight writes the row it wrote", not {"mentor_clear", "mentor_shove_line"} & set(row), sorted(row))
f, _, _ = played(bear_fight(), 2)
old = json.loads(FightService.row(f, "bear"))
old["fight"].pop("mentor_shove_line", None)
back, _c, why = FightService.resume(json.dumps(old))
back, told, made = played(back, WAITS + 1)
check("...a troll fight saved before this plays on, and ends with no word", back.over == "victory" and len(by(made, "odo1057")) == 1, (why, told, back.over))

# ---- 9. out of its reach
def stepped(f, who="player"):
    """The character `who` falls back, as a round's own action: the blows struck at them for it."""
    n = f.fact_seq
    combat.act_move(f, f.get(who), "back", None)
    return [x for x in facts.since(f, n) if x.kind == "blow"]


for walker in ("player", "p2"):
    f, _, _ = played(bear_fight("Tamsin Reed", "Oswin Hale"), 2)
    blows = stepped(f, walker)
    check(f"9. held, it strikes nobody who steps away ({walker}), and the other is in the way still (f1107)", not blows and not combat.clear_to_strike(f)
          and [p.id for p in combat.in_the_way(f)] == [{"player": "p2", "p2": "player"}[walker]], blows)
    f.mentor_clear.append({"player": "p2", "p2": "player"}[walker])
    check("...until they say that they are clear", combat.clear_to_strike(f), combat.in_the_way(f))
    f, told, made = played(rebuilt(f))
    check("...he strikes on that round", struck(f, told, made, CLEAR), (f.over, told))
f = bear_fight("Tamsin Reed", "Oswin Hale")
stepped(f)
f, told, made = played(f, 2)
check("...one step taken before he had it held is no word while somebody still stands there", waiting(f) is True and not combat.clear_to_strike(f), told)
f, _, _ = played(bear_fight())
f.battlefield.zones["bank"] = next(iter(f.battlefield.zones.values())).model_copy(update={"id": "bank", "name": "the bank"})
bf.enter_zone(f, f.player, "bank")
f, told, made = played(f)
check("...with nobody there when he takes hold of it he waits for no word, and is not said to", f.over == "victory" and CLEAR in told and HELD not in told,
      (f.over, told))
f, _, _ = played(bear_fight(), 2)
wolf = fighter("e2", "enemy", name="a wolf")
combat.enters(f, wolf)
stepped(f)
bf.engage(f, f.player, wolf)
check("...nor is a step with something else still on them", not combat.clear_to_strike(f), f.player.engaged_with)

# ---- 10. her fight, in the scene
check("10. the data as shipped passes the startup check", mentor.problems(mentor.M) == [], mentor.problems(mentor.M))
for what, edit in (("no number of rounds", {"waits": None}), ("a number that would never wait", {"waits": 0}), ("a missing line", {"held_narrate": " "}),
                   ("a slot nothing fills", {"shove_narrate": "{weapon} comes round."})):
    got = mentor.problems({**mentor.M, "troll_combat": {**C, **edit}})
    check(f"...{what} is refused", len(got) == 1 and next(iter(edit)) in got[0], got)
check("...her sword has no name", "Hollowmourn" not in json.dumps(mentor.M))

ASKED = []


def reply(u, k):
    said = u.split('THEY SAY: "')[1].split('"')[0]
    ASKED.append((said, "they_are_clear" in u, "they_are_clear" in k["format"]["properties"], u))
    return {"speech": LINES_SAID[len(ASKED) % 3], "intent": "small_talk", **({"they_are_clear": said in ("All right, I'm out of there!", "Maren, attack the troll!")} if ASKED[-1][2] else {})}


LINES_SAID = ["It is only a scratch.", "Trouble, mostly.", "Good. Stay where you are."]            # never the same line twice running
stub.a_NPCReply = reply
stub.a_NPCVoice = lambda u, k: {"passage": f'"{LINES_SAID[len(ASKED) % 3]}"'}


def her_fight(name):
    """The troll come at the character, the mentor beside them in the wood with the wolves dead."""
    g = simlib.campaign(name, "warrior", seed=5, location="greywood", never_mentor=False)
    w = g.scene
    w.open_world()
    simlib.notes_seen(w)
    w.mentor_put(w.mentor_record(), "greywood")
    mentor.set_stage(w.player, "harvest")
    w.begin_going_along(w.acting, mentor.ID, ["parth", "greywood"], "guild_house")
    assert w.mentor_troll_comes("skinned")
    return g, w


PLAYED, real_round = [], FightService.round


def round_played(self, f, action):
    PLAYED.append(f)                                         # a line tried again plays its round on the fight as it was saved
    return real_round(self, f, action)


FightService.round = round_played


def says(w, line, kind="talk"):
    """One line of the fight, read as this kind: the fight after it, what her request was, and what the round told."""
    CHOICE[0], n = {"kind": kind, "target": "", "approach": ""}, len(ASKED)
    w.combat.fight.story = []
    w.store.save_combat(w.combat.to_json())
    w.turn(line)
    CHOICE[0] = {"kind": "defend"}
    f = w.combat.fight if w.combat else PLAYED[-1]
    return f, ASKED[n:], list(f.story)


g, w = her_fight("troll1057")
f, asked, _ = says(w, "Maren, what is that thing?")
S = __import__("engine.reply", fromlist=["R"]).R["standing_by"]
check("...before she has it held she fights, and is told so when she answers; she is asked whether they are clear (f1158)",
      f.round == 1 and len(asked) == 1 and S["near"] in asked[0][3] and asked[0][1] and asked[0][2], (f.round, [a[:3] for a in asked]))
stories = []
for _ in range(2):
    w.combat.fight.story = []
    w.combat.turn("I set my guard")
    stories.append(list(w.combat.fight.story))
f = w.combat.fight
check("...her two rounds are told in her data's words, and she waits on a word", any(s.startswith(C["hurt_narrate"]) and "[h" in s for s in stories[0])
      and C["held_narrate"] in stories[1]
      and waiting(f) is True, stories)
was = (f.round, f.mentor_stalls, f.mentor_struck)
f, asked, _ = says(w, "Maren, is it bad?")
check("...a line to her that is no word is answered by one who waits, and costs no round", (f.round, f.mentor_stalls, f.mentor_struck) == was and waiting(f) is True
      and len(asked) == 1 and S["waits"] in asked[0][3] and asked[0][1] and asked[0][2], ((f.round, f.mentor_stalls), was, [a[:3] for a in asked]))
f, asked, told = says(w, "All right, I'm out of there!")
check("...the word, said to nobody by name, is hers: the round is played at once, and she ends it in that round under the line for a word",
      len(asked) == 1 and f.over == "victory" and f.mentor_struck and f.round == was[0] + 1 and C["strike_narrate"] in told and C["shove_narrate"] not in told,
      (f.over, f.round, was, told))
check("...the character did nothing in it but guard", not [x for x in f.facts if x.by == f.player.id and x.kind == "blow"], [x for x in f.facts if x.by == f.player.id])
g.close()

g, w = her_fight("troll1057b")
for _ in range(2):
    w.combat.turn("I set my guard")
was = w.combat.fight.round
f, asked, told = says(w, "wait", kind="other")
check("...a bare command read as nothing in particular is not said to her", not asked, asked)
f, asked, told = says(w, "Maren, that thing will kill you!")
check("...a word to her with an attack in it is hers to answer, and no word", len(asked) == 1 and waiting(f) is True, (asked, f.over))
f, asked, told = says(w, "Maren, attack the troll!")
check("...an order to her to attack is hers to answer too, and the word", len(asked) == 1 and f.over == "victory" and C["strike_narrate"] in told, (f.over, told))
g.close()

g, w = her_fight("troll1057d")
f, _, _ = says(w, "I run for it!", kind="flee")
check("...(f1182) to run from it before she has it held is getting out of the way: a round goes by", f.round == 2 and not f.over, (f.round, f.over))
f.mentor_clear.clear()
for _ in range(2):
    w.combat.turn("I set my guard")
f, asked, told = says(w, "I run for it!", kind="flee")
check("...held, it is after nobody: to run is to get out of her way, and she strikes on it", not asked and f.over == "victory" and C["strike_narrate"] in told, (f.over, told))
g.close()

g, w = her_fight("troll1057c")
f = w.combat.fight
for _ in range(3 + WAITS):
    if not f.over:
        w.combat.turn("I set my guard")
check("...with no word she shoves them clear and ends it all the same", f.over == "victory" and C["shove_narrate"] in f.story
      and C["strike_narrate"] not in f.story, (f.over, f.round, f.story))
g.close()

if bad:
    print(f"\n{len(bad)} FAILED", file=sys.__stdout__)
    sys.exit(1)
print("\nall passed", file=sys.__stdout__)
