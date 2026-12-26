"""(f863) Anyone who answers a line in a fight they are not fighting in is told how it stands and what the game decided they do in
it (docs/design/48 row M11, machinery 6). The class is everyone standing by a fight: one helper (scenes/combat_scene.py
CombatScene.standing_by) builds the telling for a pair, the person about to speak and the character whose line they answer, from
that character's fight: the round, how that character's own fighter is, who fights beside them, who is against them, who is out of
it; then, only for one who is no fighter of the fight, what the game decided they do: speak and nothing else, or, for the one who
holds the fight's floor (engine/combat.py holds_floor: the floor on and its holder that person), speak and catch a blow that would
kill. The words are data (data/rules/reply.yaml standing_by), checked at startup. Held:
1. a townsperson of the test's own at a fight the test builds, the character's fighter hurt, spoken to through the turn: their
   request carries how it stands and the "only speak" line, not the floor's; no round; nothing of it is afterwards in the
   character's knowledge or the person's memory, or in WHAT YOU KNOW (so no reply can name it as revealed), or on the page; the
   same for the decided reply's decision and its speech;
2. a floor the test builds, its holder that townsperson: they are handed the floor's line, a second townsperson "only speak"; the
   floor on and no holder, or a holder and the floor off: nobody is handed the floor's line;
3. a person with a fighter in the fight (an ally made of them): no "decided" line, and never listed to themselves (nor she, in
   the troll fight);
4. her, at `hunt`, the wolves: what mentor_fight_facts returns is the helper's, with the floor's line, under RIGHT NOW IN THE
   FIGHT in her request; the troll: how it stands and no "decided" line; her subjects and rules read as they read before;
5. doc 45 rule 8: a fight with two characters' fighters, the second's hurt and the first's not: her answer to the second and a
   townsperson's request for the second carry the second's condition, the first's the first's; (f1054) a remark said to the second
   carries neither's;
   the first's fighter is named to the townsperson only as they know that character (knows_as), else as nameless;
   pinned, unchanged: the second's line to a townsperson through the turn falls to the fight's reader (on_talk takes no id);
6. the fight saved and resumed: the holder comes back; an empty holder is not in the row; an older row with the floor and no
   holder is read as hers, by her record's id;
7. (f1054) a remark said by someone standing by a fight: what the game decided they do is among what they know, by their own part
   (only speak, or hold the floor), and it is words alone, whatever comes back; a fighter of the fight is told neither; what it is told
   of the fight otherwise is its moment's (npc/unasked.py);
8. a fight over, and no fight: no telling in a request, and no part in a remark;
9. the startup check refuses a missing line, a dash, an unknown place in a line, and a line that would read as forced.
Run: python tools/sim/standing_by_863_test.py"""
import json
import random
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 863)
simlib.install(stub)
CHOICE = [{"kind": "attack", "target": "e1"}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))
stub.a_Narration = lambda u, k: {"text": "The fight goes on."}
import config                                                                                        # noqa: E402
from engine import combat, mentor, operation, regard, streams                                        # noqa: E402
from engine import reply as reply_rules                                                              # noqa: E402
from npc import unasked, voiced                                                                      # noqa: E402
from npc.models import NPC                                                                           # noqa: E402
from ui import console                                                                               # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


ASKED = []                                                   # (title, the operation open when asked, the request's user text)
real = simlib.below()


def chat(**k):
    op = operation.current()
    words = "\n".join(str(m.get("content", "")) for m in k["messages"] if m.get("role") == "user")
    ASKED.append((k["format"].get("title"), op.kind if op is not None else None, words))
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat)
SHOWN = simlib.quiet_console()
SAID = []
console.put("say", lambda t, s="": SAID.append((s, str(t))))
console.put("npc_says", lambda s, t, g="": SAID.append((s, str(t))))
console.put("dialogue", lambda b, s, t, a: SAID.append((s, str(t))))
console.put("combat_state", lambda data: False)
console.put("combat_panel", lambda lines: None)

ROUND = "A fight is going on around you. It is in round {round}."
THEM = "The one you are speaking with is {condition}."
AGAINST = "Against them: {list}."
ONLY = ("You are not fighting in it. What the game has decided you do in the fight: you speak, and nothing else. You strike no one, "
        "shield no one, tend no one and lead no one away.")
FLOOR = ("You are not fighting in it. What the game has decided you do in the fight: you speak, and you catch a blow that would kill "
         "the one you are speaking with. You strike no one and lead no one away.")
UNNAMED = "another traveller, whose name you do not know"
TALKS = ("NPCReply", "NPCSpeech", "NPCDecision", "NPCVoice")
HER = mentor.M["npc"]["id"]


def since(n, *titles):
    return [a for a in ASKED[n:] if a[0] in titles]


def state(f):
    return f.round, {x.id: (round(x.hp, 3), x.zone_id, x.alive) for x in f.fighters}, f.fact_seq, len(f.hits)


def them(cond):
    return THEM.format(condition=cond)


def hurt(fighter, share=0.4):
    fighter.hp = max(1, int(fighter.max_hp * share))
    return combat.condition(fighter)


def floor(f, on, holder):
    """The floor set on a fight the test built, and its holder where the fight has the field."""
    f.mentor = on
    if "floor_holder" in type(f).model_fields:
        f.floor_holder = holder


def saved(w):
    w.store.save_combat(w.combat.to_json())


def standing(w, person, who):
    got = getattr(w.combat, "standing_by", None) if w.combat is not None else None
    return list(got(person, who).lines) if got else []


def plain(name, place="guild_house"):
    from engine import battlefield_builder as bb
    from scenes import combat_scene as cs
    from services.fight import FightSpec
    g = simlib.campaign(name, cls="warrior", seed=863, location=place)
    w = g.scene
    w.enter(place)
    wolf = w.world.bestiary["wolf"]
    foes = [combat.fighter_from_creature(wolf, 1, "normal", f"e{i}", f"wolf {i}", "near") for i in (1, 2)]
    for e in foes:
        e.hp = e.max_hp = 600
        e.behaviors["fearless"] = 1
    fight, _ = cs.service_of(w, random.Random(7)).begin(FightSpec(creature=wolf, enemies=foes, battlefield=bb.duel_ground(),
                                                                   place="the test ground"))
    w.combat = cs.CombatScene(w, fight, wolf.name)
    w.combat.show()
    w.store.save_combat(w.combat.to_json())
    return g, w


def person(w, nid, name, role):
    p = NPC(id=nid, name=name, people="human", role=role, location=w.player.location, traits=[], trust=50)
    regard.own(p, w.acting).name_known = True
    w.store.save_npc(p)
    return p


# ---- 1. a townsperson of the test's own, standing by a fight the test builds, the character's fighter hurt
g, w = plain("standby863")
odo = person(w, "odo863", "Odo Marr", "guild_clerk")
w.present, w.residents = [odo], [odo]
f = w.combat.fight
mine = hurt(f.player)
saved(w)
known0 = list(w.player.character.knowledge)
before, n, sh, s = state(f), len(ASKED), len(SHOWN), len(SAID)
w.turn("Odo, get behind the counter!")
f = w.combat.fight
asked = since(n, *TALKS)
req = asked[0][2] if asked else ""
check("1. a person standing by, spoken to: answered by the talk road, no round", asked and state(f) == before, ([a[:2] for a in ASKED[n:]], state(f) == before))
check("...their request says a fight is going on and its round", ROUND.format(round=f.round) in req, req.split("RIGHT NOW YOU ALSO KNOW", 1)[-1][:600])
check("...how the one speaking to them is, by that character's own fighter", them(mine) in req and mine != "barely touched", (mine, req.split("RIGHT NOW YOU ALSO KNOW", 1)[-1][:600]))
check("...who is against them, each with how they are", AGAINST.format(list="the first wolf, barely touched; the second wolf, barely touched") in req,
      req.split("RIGHT NOW YOU ALSO KNOW", 1)[-1][:600])
check("...and what the game decided they do: they speak, and nothing else", ONLY in req and FLOOR not in req)
know = req.split("WHAT YOU KNOW:", 1)[-1].split("RIGHT NOW YOU ALSO KNOW", 1)[0] if "WHAT YOU KNOW:" in req else ""
check("...handed with the lines about the moment (RIGHT NOW YOU ALSO KNOW), never among what they know (no fact id: no reply can "
      "name it as revealed)", ONLY in req.split("RIGHT NOW YOU ALSO KNOW", 1)[-1] and ONLY not in know and "A fight is going on" not in know)
told = [x for x in SAID[s:]] + [x for x in SHOWN[sh:]]
check("...and nothing of it on the page", not any("A fight is going on" in str(t) or "What the game has decided" in str(t) for t in told), told)
mem = [m.text for m in w.store.load_npc(odo.id).memories]
check("...nothing of it in the character's knowledge or the person's memory", w.player.character.knowledge == known0
      and not any("fight is going on" in t or "game has decided" in t for t in mem), (w.player.character.knowledge, mem))

# the decided reply: the decision's request and its speech both carry it
reply_rules.R["decide_then_speak"] = True
n = len(ASKED)
w.turn("Odo, keep your head down!")
reply_rules.R["decide_then_speak"] = False
dec, spk = since(n, "NPCDecision"), since(n, "NPCSpeech")
check("1b. a decided reply: the decision's request carries how it stands and the only-speak line",
      dec and ONLY in dec[0][2] and them(mine) in dec[0][2], [a[:2] for a in ASKED[n:]])
check("...and the speech's request too", spk and ONLY in spk[0][2] and them(mine) in spk[0][2], [a[:2] for a in ASKED[n:]])
d = getattr(w, "decision", None)
check("...never one of the things they could tell (no reply can name it as revealed)", d is not None
      and not any("fight is going on" in c.text or "game has decided" in c.text for c in d.candidates), d and d.candidates)
mem = [m.text for m in w.store.load_npc(odo.id).memories]
check("...nothing of it kept afterwards", w.player.character.knowledge == known0 and not any("game has decided" in t for t in mem))

# ---- 2. a floor the test builds, held by that townsperson; a second townsperson standing by is told only to speak
brin = person(w, "brin863", "Brin Hale", "herbalist")
w.present = [odo, brin]
f = w.combat.fight
floor(f, True, odo.id)
o_lines, b_lines = standing(w, odo.id, w.acting), standing(w, brin.id, w.acting)
check("2. the floor's holder is handed the floor's line, not only-speak", FLOOR in o_lines and ONLY not in o_lines, o_lines)
check("...a second person standing by the same fight is handed only-speak", ONLY in b_lines and FLOOR not in b_lines, b_lines)
check("...the floor and its holder read by one function", getattr(combat, "holds_floor", None) is not None
      and combat.holds_floor(f, odo.id) and not combat.holds_floor(f, brin.id))
saved(w)
n = len(ASKED)
before = state(f)
w.turn("Odo, stay back!")
asked = since(n, *TALKS)
check("...through the turn, their request carries it; no round", asked and FLOOR in asked[0][2] and state(w.combat.fight) == before,
      [a[:2] for a in ASKED[n:]])
f = w.combat.fight
floor(f, True, "")
lines = standing(w, odo.id, w.acting)
check("the floor on and no holder: nobody is handed the floor's line", lines and FLOOR not in lines and ONLY in lines, lines)
floor(f, False, odo.id)
lines = standing(w, odo.id, w.acting)
check("a holder and the floor off: nobody is handed the floor's line", lines and FLOOR not in lines and ONLY in lines
      and not combat.holds_floor(f, odo.id) if hasattr(combat, "holds_floor") else False, lines)
floor(f, False, "")

# ---- 3. a person with a fighter of their own in the fight: told how it stands, no "decided" line
jory = person(w, "jory863", "Jory Pell", "guard")
ally = combat.fighter_from_creature(w.world.bestiary["wolf"], 1, "normal", f"ally_npc_{jory.id}", "Jory Pell", "near")
ally.side = "ally"
combat.enters(f, ally)
lines = standing(w, jory.id, w.acting)
check("3. a person fighting in it: how it stands, and no decided line", lines and ROUND.format(round=f.round) in lines
      and ONLY not in lines and FLOOR not in lines, lines)
check("...and they are never listed to themselves: nothing names their own fighter", not any("Jory" in x for x in lines), lines)
check("...they stand by no more (one function says who fights, for the helper and bystanders alike)",
      jory.id not in w.combat.bystanders(w.acting) and getattr(combat, "fights_in", None) is not None
      and combat.fights_in(f, jory.id, jory.name) and not combat.fights_in(f, odo.id, odo.name))
f.fighters = [x for x in f.fighters if x.id != ally.id]
floor(f, False, "")
w.store.save_combat(w.combat.to_json())

# ---- 7. (f1054) a remark said by someone standing by, through the turn: words alone, whatever comes back, and what its moment tells
real_take = w.take_line
WOLF = unasked.Moment("m863", "A wolf has just come at the counter.", tells=(unasked.Tell("what they saw it do"),))
stub.a_NPCVoice = lambda u, k: {"passage": '"It came straight at me!" Odo gets between you and the wolf.'}


def take(text):
    out = real_take(text)
    w.remark_due(odo.id, WOLF, of=w.acting)
    return out


w.take_line = take
CHOICE[0] = {"kind": "attack", "target": "e1"}
w.present = [odo]
n = len(ASKED)
w.turn("I cut at wolf 1")
w.take_line = real_take
f = w.combat.fight
rem = since(n, "NPCVoice")
check("7. a remark from someone standing by is asked for as words alone", len(rem) == 1 and rem[0][2].split("SHAPE: ")[-1].startswith(voiced.V["unasked"]["words"]),
      [a[:2] for a in ASKED[n:]])
check("...and they speak, and nothing else: what they would do in the fight is not shown", w.store.load_story()[1]["text"] == '"It came straight at me!"', w.store.load_story()[1])
KNOWN = voiced.V["unasked"]["standing_by"]
known = rem[0][2].split("KNOW: ")[-1].split("\n")[0] if rem else ""
check("...with what the game decided he does in it: he only speaks", known == unasked.standing_by("only_speak", odo.gender) and "strike" in known, known)
floor(f, True, odo.id)
check("...by his own part: the floor's holder catches a blow and another only speaks, a fighter of it has none", KNOWN["floor"] != KNOWN["only_speak"]
      and w.combat.part_of(odo.id, odo.name) == "floor" and w.combat.part_of(brin.id, brin.name) == "only_speak" and w.combat.part_of(w.acting, w.player.character.name) == "",
      [w.combat.part_of(x.id, x.name) for x in (odo, brin)])
floor(f, False, "")
check("...what it is told of the fight otherwise is its moment's: no round, nobody's condition", rem and WOLF.happened in rem[0][2] and "A fight is going on" not in rem[0][2]
      and them(combat.condition(f.player)) not in rem[0][2], rem and rem[0][2][-600:])

# ---- 5. rule 8 (doc 45): a second character's fighter beside the first's, the second's hurt and the first's not
import scenes.combat_scene as cs                                                                     # noqa: E402
real_service_of = cs.service_of
second = simlib.stood_beside(w, "second")
second.character.name = "Oswin Hale"
regard.own(odo, "second").name_known = True
two = combat.fighter_from_character(second.character, "second")
combat.enters(f, two)
f.players.append("second")


def two_cast(ws_, dice=None):
    s_ = real_service_of(ws_, dice)
    s_.characters = [ws_.player.character, second.character]
    return s_


cs.service_of = two_cast
w.characters = lambda: [w.player.character, second.character]      # the scene's two, as a scene holding both will
f.player.hp = f.player.max_hp
first_c = combat.condition(f.player)
second_c = hurt(two, 0.2)
saved(w)
check("(rule 8: the cast holds both, the second's fighter hurt, the first's not)", w.combat.viewer("second") == "second" and first_c != second_c,
      (first_c, second_c))
t2 = w.talk_request(odo, "second", "get behind the counter!", convo=[], stance="")
t1 = w.talk_request(odo, w.acting, "get behind the counter!", convo=[], stance="")
x2, x1 = " ".join(t2.args["extra"]), " ".join(t1.args["extra"])
check("5. rule 8: a townsperson's request for the second carries the second's condition, not the first's", them(second_c) in x2 and them(first_c) not in x2, x2)
check("...for the first, the first's", them(first_c) in x1 and them(second_c) not in x1, x1)
check("...and for the second, the first's fighter is one fighting beside them, nameless to one never given the first's name",
      f"Fighting beside them: {UNNAMED}, " in x2 and w.player.character.name not in x2, x2)
seen = regard.own(odo, w.acting)
seen.knows_as, seen.knows_as_source = "Arwen", "self"          # as an introduction writes it (npc/life.py); not the real name
x2 = " ".join(w.talk_request(odo, "second", "get behind the counter!", convo=[], stance="").args["extra"])
check("...and by the name they were given, once given it, which is not the character's real one",
      "Fighting beside them: Arwen, " in x2 and UNNAMED not in x2 and w.player.character.name not in x2, x2)
seen.knows_as = seen.knows_as_source = ""
w.remark_due(odo.id, WOLF, of="second")
n = len(ASKED)
w.say_remarks("")
rem = since(n, "NPCVoice")
check("...a remark said to the second carries neither's condition", rem and them(second_c) not in rem[0][2] and them(first_c) not in rem[0][2], [a[:2] for a in ASKED[n:]])
# the pinned debt stays: a second character's line to a townsperson is not taken by the talk road (on_talk takes no id)
CHOICE[0] = {"kind": "attack", "target": "e1"}
n = len(ASKED)
w.combat.turn("Odo, get behind the counter!", who="second")
check("(known, kept) the second's line to a townsperson falls to the fight's reader", since(n, "CombatIntent") and not since(n, *TALKS[:3]),
      [a[:2] for a in ASKED[n:]])
cs.service_of = real_service_of
del w.player_of
del w.characters

# ---- 8. the fight over, and no fight: no telling
f = w.combat.fight
f.over = "victory"
t = w.talk_request(odo, w.acting, "get behind the counter!", convo=[], stance="")
check("8. the fight over: no telling", not any("fight is going on" in x or "game has decided" in x for x in t.args["extra"]), t.args["extra"])
check("...and no part in it for a remark", w.combat.part_of(odo.id, odo.name) == "")
f.over = ""
w.combat = None
w.store.save_combat(None)
t = w.talk_request(odo, w.acting, "get behind the counter!", convo=[], stance="")
check("...no fight: no telling", not any("fight is going on" in x or "game has decided" in x for x in t.args["extra"]), t.args["extra"])
g.close()

# ---- 6. saved and resumed
from services.fight import FightService                                                              # noqa: E402
g, w = plain("resume863")
f = w.combat.fight
row = json.loads(FightService.row(f, "wolf"))
check("6. an empty holder is not in the row", "floor_holder" not in row["fight"], sorted(row["fight"])[:8])
floor(f, True, "odo863")
back, _c, why = FightService.resume(FightService.row(f, "wolf"))
check("...a holder comes back with the fight", back is not None and getattr(back, "floor_holder", None) == "odo863", (why, back and getattr(back, "floor_holder", None)))
old = json.loads(FightService.row(f, "wolf"))
old["fight"].pop("floor_holder", None)
back, _c, why = FightService.resume(json.dumps(old))
check("...a row from before the holder, the floor on: read as hers, by her record's id", back is not None and getattr(back, "floor_holder", None) == HER,
      (why, back and getattr(back, "floor_holder", None)))
floor(f, False, "")
old = json.loads(FightService.row(f, "wolf"))
old["fight"].pop("floor_holder", None)
back, _c, why = FightService.resume(json.dumps(old))
check("...one with no floor: no holder", back is not None and not getattr(back, "floor_holder", ""), (why, back and getattr(back, "floor_holder", None)))
g.close()


# ---- 4. her, at `hunt`: the wolves, then the troll
def hunt(name):
    g = simlib.campaign(name, "warrior", seed=5, location="greywood", never_mentor=False)
    w = g.scene
    w.narrate = lambda e, t="": None
    w.show_exits = lambda *a, **k: None
    config.TURN_LOG_PATH = str(simlib.saves_path(f"{name}_turns.jsonl"))
    mentor.set_stage(w.player, "hunt")
    w.player.mentor.update({"introduced": True, "briefed": True})
    w.mentor_join_party()
    g.store.save_player(w.player)
    if mentor.record_owed(g.store):                           # her record, in no place, as a campaign's opening makes it (f857)
        from npc import authored
        g.store.save_npc(authored.make(mentor.M["npc"], w.world))
    return g, w


def old_facts(f):
    """What mentor_fight_facts said before f863, for her subjects' reading."""
    def line(x):
        states = ", ".join(f"{k} ({v} more round{'' if v == 1 else 's'})" if v < 99 else k for k, v in x.statuses.items())
        return f"{x.name} ({combat.condition(x)}{', ' + states if states else ''})"
    foes = "; ".join(line(e) for e in f.fighters if e.side == "enemy" and e.alive) or "none left"
    return f"round {f.round}. You: {line(f.player)}. Enemies: {foes}."


g, w = hunt("hunt863")
stub.plan = [{"kind": "search", "seek": "wolves"}]
w.turn("I search for wolves")
stub.plan = None
f = w.combat.fight if w.combat else None
check("(the wolves found: her hunt, her floor, held by her record)", f is not None and f.mentor and not f.mentor_troll
      and getattr(f, "floor_holder", None) == HER, f and getattr(f, "floor_holder", None))
for e in f.enemies():
    e.hp = e.max_hp = 600
mine = hurt(f.player, 0.6)
saved(w)
from scenes import mentor_actions as ma                                                              # noqa: E402
try:
    facts = w.mentor_fight_facts(w.acting)
except TypeError:
    facts = w.mentor_fight_facts()
lines = standing(w, HER, w.acting)
check("4. her facts are the helper's, for the character's fight", lines and facts == " ".join(lines), (facts, lines))
check("...with the floor's line: she stands by and holds it", FLOOR in facts and ONLY not in facts, facts)
check("...which never says she does nothing else, or tends no one (the game has her throw draughts)", "nothing else" not in facts
      and "tend no one" not in facts, facts)
CHOICE[0] = {"kind": "talk", "target": "", "approach": ""}
n = len(ASKED)
w.turn("Maren, how many are left?")
mr = since(n, "MentorReply")
check("...under RIGHT NOW IN THE FIGHT in her request", mr and "RIGHT NOW IN THE FIGHT" in mr[0][2] and FLOOR in mr[0][2].split("RIGHT NOW IN THE FIGHT", 1)[-1]
      and them(mine) in mr[0][2], [a[:2] for a in ASKED[n:]])
# her subjects and her rules read from the line and what the fight holds, never from the telling's own words
from engine.effects import put_status                                                                # noqa: E402
f = w.combat.fight
put_status(f.enemies()[0], "burning", 2)
saved(w)
got = w.combat.standing_by(HER, w.acting) if hasattr(w.combat, "standing_by") else None
held = getattr(got, "held", "") if got else ""
for q in ("how many are left?", "what does burning do?", "how do I hit harder?", "where are you from?", "what do I type to drink?"):
    old, new = q + " " + old_facts(f), q + " " + held
    check(f"her subjects and rules for {q!r} read as before the telling (by words and by the embedder)",
          got is not None and mentor.topics_by_words(old) == mentor.topics_by_words(new) and mentor.topics_in(old) == mentor.topics_in(new)
          and mentor.rules_for(old) == mentor.rules_for(new), (held, mentor.topics_by_words(old), mentor.topics_by_words(new)))
    from engine import relevance
    mot = lambda a: bool(relevance.pick(a, [mentor.M["chat"]["motivation_about"]], 1))
    check(f"...what of her she is given for {q!r} (about_her), her motivation, her objective and her whole fact sheet, as before",
          got is not None and mentor.about_her(w.player, old) == mentor.about_her(w.player, new) and mot(old) == mot(new)
          and mentor.wants_objective(old) == mentor.wants_objective(new)
          and mentor.facts(w.player, "Greywood", old) == mentor.facts(w.player, "Greywood", new),
          (mentor.about_her(w.player, old), mentor.about_her(w.player, new), mot(old), mot(new)))
check("...and the statuses are in what she is told, as before", "burning (2 more rounds)" in " ".join(standing(w, HER, w.acting)))

# ---- 5. rule 8, her: the second's fighter hurt, the first's not
two_rec = {k: v for k, v in w.player.mentor.items() if k not in ("chat", "said")}
second = simlib.stood_beside(w, "second", mentor=two_rec)
two = combat.fighter_from_character(second.character, "second")
combat.enters(f, two)
f.players.append("second")
cs.service_of = two_cast
w.characters = lambda: [w.player.character, second.character]
f.player.hp = f.player.max_hp
first_c, second_c = combat.condition(f.player), hurt(two, 0.2)
saved(w)
try:
    f2, f1 = w.mentor_fight_facts("second"), w.mentor_fight_facts(w.acting)
except TypeError:
    f2 = f1 = w.mentor_fight_facts()
check("5. rule 8: her facts for the second carry the second's condition; the first's the first's",
      them(second_c) in f2 and them(first_c) not in f2 and them(first_c) in f1 and them(second_c) not in f1, (f2, f1))
n = len(ASKED)
before = state(f)
w.combat.turn("Maren, how many are left?", who="second")
mr = since(n, "MentorReply")
check("...through the fight's turn for the second: her request carries the second's condition", mr and them(second_c) in mr[0][2]
      and them(first_c) not in mr[0][2] and state(w.combat.fight) == before, [a[:2] for a in ASKED[n:]])
cs.service_of = real_service_of
del w.player_of
del w.characters
g.close()

g, w = hunt("troll863")
mentor.set_stage(w.player, "harvest")
w.mentor_troll()
tf = w.combat.fight
check("(the troll fight: she fights in it, the floor hers)", tf.mentor_troll and getattr(tf, "floor_holder", None) == HER)
try:
    facts = w.mentor_fight_facts(w.acting)
except TypeError:
    facts = w.mentor_fight_facts()
check("4. the troll: she is told how it stands, and no decided line (she fights)", ROUND.format(round=tf.round) in facts
      and "Against them: the troll" in facts and ONLY not in facts and FLOOR not in facts, facts)
her_names = {mentor.NAME, mentor.NAME.split()[0], mentor.M["unnamed"]} | ({combat.called(tf, tf.player.id, tf.mentor_ally)} if tf.mentor_ally else set())
check("...and she is never listed to herself: nothing she is handed names her or her label", tf.mentor_ally is not None
      and not any(n and n in facts for n in her_names), (her_names, facts))
g.close()

# ---- 9. the startup check
import copy                                                                                          # noqa: E402
good = copy.deepcopy(reply_rules.R)
check("9. the data as shipped passes", not reply_rules.problems(good) and isinstance(good.get("standing_by"), dict), reply_rules.problems(good))
for what, edit in (("a missing line", lambda d: d["standing_by"].pop("only_speak")),
                   ("a dash in a line", lambda d: d["standing_by"].__setitem__("round", "A fight is on — round {round}.")),
                   ("an unknown place in a line", lambda d: d["standing_by"].__setitem__("them", "The one you are speaking with is {state}.")),
                   ("a line that would read as forced", lambda d: d["standing_by"].__setitem__("only_speak", "[THE GAME HAS DECIDED: you speak.]"))):
    d = copy.deepcopy(reply_rules.R)
    try:
        edit(d)
        got = reply_rules.problems(d)
    except Exception as e:                                   # the block is not there yet
        got = []
    check(f"...{what} is refused", any("standing_by" in p for p in got), got)

SPY()
if bad:
    print(f"\n{len(bad)} FAILED", file=sys.__stdout__)
    sys.exit(1)
print("\nall passed", file=sys.__stdout__)
