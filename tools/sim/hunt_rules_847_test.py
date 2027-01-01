"""(f847) A way out a fight forbids is refused before the attempt, and the pane says so from the first showing; a line to a bystander is
theirs (doc 42 step 1h, row H2; docs/design/46 section C). Every blind tester met the first wolf hunt as broken: nothing before the
first blow said the hunt was theirs alone, "Maren, attack the wolves!" was read as the player's own attack and spent the turn (the
fight asked addressing about its allies only, and she stands back), and running was refused only once tried. The owner, 2026-11-25:
"the tutorial should be forced to go through the motions (think like a pokemon tutorial where you can't run)". (f1059) She is one of the
people here, so what is said to her is hers as it is anyone's; what she says of the hunt herself is day_1056_test's.
Held here, through the real turn:
- the first hunt: the pane's line from the fight's first showing, the terminal's pane too; "I run", a taming and words at the wolves:
  no round, no health, no dice, no fact, no telling of a round, the pane's own words, and no "You attack instead."; the same in the
  troll's fight; a flight or words asked of the service directly are never tried; a fight that allows fleeing: the flight tried;
- lines to her in the hunt, read by engine/addressing.py: whatever they ask of her, hers to answer, by the talk road, no round and no
  reading of the fight's; a question to nobody, with nobody else there, is hers; a line with any clause said to no one ("Maren, watch
  this. Stab wolf 1."), the player's own part, or only her name in it: the fight's reader's; "Hey Maren take the left wolf" (no comma)
  is said to no one by addressing (f841) and is the reader's; a shield held over her says that she is not in this fight;
- a fight that is not hers while she goes along: she stands by in it too, and a line to her is hers;
- any person present who is not fighting: they answer, by the talk road they answer by outside a fight, no round, no reading of the
  fight's, no model call inside the line's transaction (f470), and nothing changes hands: finished work for them is not handed in
  mid-fight, and the same line after the fight hands it in; a line with a clause of the player's own is the reader's;
- rule 8 of doc 45: a second character beside the first types the flight: refused at no cost, and the first character's record and
  the fight's round are as they were; their line to one standing by falls to the fight's reader (a known fault: on_talk takes no id).
Run: python tools/sim/hunt_rules_847_test.py"""
import json
import random
import sys
sys.path.insert(0, ".")
import simlib
from types import SimpleNamespace as NS
stub = simlib.Stub("warrior", 847)
simlib.install(stub)
CHOICE = [{"kind": "attack", "target": "e0"}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))
stub.a_Narration = lambda u, k: {"text": "The fight goes on."}
import config                                                                                        # noqa: E402
from engine import battlefield_builder as bb                                                         # noqa: E402
from engine import combat, ground_words, mentor, obligations, operation, regard, streams             # noqa: E402
from npc.models import NPC                                                                           # noqa: E402
from scenes import combat_scene as cs                                                                # noqa: E402
from services.fight import FightSpec, RoundIntent                                                    # noqa: E402
from ui import console                                                                               # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


ASKED = []                                                   # (title, the operation open when asked, or None)
real = simlib.below()


def chat(**k):
    op = operation.current()
    ASKED.append((k["format"].get("title"), op.kind if op is not None else None))
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)
SHOWN = simlib.quiet_console()
PANES, PANEL = [], []
console.put("combat_state", lambda data: (PANES.append(data) if data else None) or False)
console.put("combat_panel", lambda lines: PANEL.append(list(lines)))
DICE = {}
_begin = streams.begin


def begin(*a, **k):                                          # the fight's die as each input begins: a line that rolls nothing leaves it so
    _begin(*a, **k)
    DICE["combat"] = streams.get("combat").getstate()


streams.begin = begin

CANT_RUN, NO_WORDS = ground_words.say("no_flight"), ground_words.say("no_words")
TALK = ("NPCReply", "NPCSpeech", "NPCDecision")

# ---- the approved line, in data beside its like, checked at startup
check("the pane's line is in data word for word", CANT_RUN == "You can't run from this one.", CANT_RUN)
check("...none of the two with a dash", not any(c in s for s in (CANT_RUN, NO_WORDS) for c in ("—", "–", " - ")))
check("...and checked at startup", not ground_words.problems(), ground_words.problems())


def state(f):
    """What a round would move: the round, each fighter's health and place, the facts written, the blows."""
    return f.round, {x.id: (round(x.hp, 3), x.zone_id, x.alive) for x in f.fighters}, f.fact_seq, len(f.hits)


def since(n, *titles):
    return [a for a in ASKED[n:] if a[0] in titles]


def notes(n):
    return [t for k, t in SHOWN[n:] if k == "note"]


def typed(w, text, **choice):
    """One line of a fight, read as this choice by the fight's reader when it comes to that: (state before, after, asked since, shown since)."""
    CHOICE[0] = choice or {"kind": "attack", "target": next((e.id for e in w.combat.fight.enemies()), "e0")}
    before, n, sh = state(w.combat.fight), len(ASKED), len(SHOWN)
    w.play(text)
    return before, state(w.combat.fight), n, sh


def refused(w, text, words, **choice):
    """A way out the fight forbids, typed: refused before the attempt, nothing spent."""
    before, after, n, sh = typed(w, text, **choice)
    what = f"{text!r} ({choice['kind']})"
    check(f"{what}: refused, no round, no health, no fact, no blow", w.stood is True and after == before, (after, before))
    check(f"{what}: no die of the fight's drawn", streams.get("combat").getstate() == DICE.get("combat"))
    check(f"{what}: the pane's own words for it, once, and no 'You attack instead.'", notes(sh).count(words) == 1
          and not any("attack instead" in t for t in notes(sh)), notes(sh))
    check(f"{what}: no telling of a round asked", not since(n, "Narration"), ASKED[n:])


def answered(w, text, **choice):
    """A line that is a bystander's: they answer it, free of a turn, and the fight's reader does not read it as an act."""
    before, after, n, _sh = typed(w, text, **choice)
    check(f"{text!r}: hers to answer, no round", since(n, *TALK) and after == before and w.last_spoken == mentor.ID,
          ([a[0] for a in ASKED[n:]], after == before, w.last_spoken))
    return n


def the_readers(w, text, why, **choice):
    """A line that stays the fight's reader's: read by it, a round played, nobody's talk."""
    before, after, n, _sh = typed(w, text, **choice)
    check(f"{text!r}: {why}; read by the fight, a round played, no talk", since(n, "CombatIntent") and after[0] == before[0] + 1
          and not since(n, *TALK), ([a[0] for a in ASKED[n:]], after[0], before[0]))


def hunt(name, stage="hunt"):
    """A campaign in the wood of the first hunt, she along, and a typed look for the wolves: the fight that is found."""
    g = simlib.campaign(name, "warrior", seed=5, location="greywood", never_mentor=False)
    w = g.scene
    w.narrate = lambda e, t="": None
    w.show_exits = lambda *a, **k: None
    config.TURN_LOG_PATH = str(simlib.saves_path(f"{name}_turns.jsonl"))
    simlib.goes_along(w, stage)
    stub.plan = [{"kind": "search", "seek": "wolves"}]
    p0 = len(PANES)
    w.play("I search for wolves")
    stub.plan = None
    for e in w.combat.fight.enemies():
        e.hp = e.max_hp = 600                                # the fight lasts
    w.store.save_combat(w.combat.to_json())
    return g, w, (PANES[p0] if len(PANES) > p0 else {})


# ---- 1. her hunt, begun through the real turn
g, w, first = hunt("hunt847")
f = w.combat.fight
check("(the wolves are found through the turn: her hunt is on, she no fighter of it)", f.mentor and not f.mentor_troll
      and not any(x.id == mentor.ID for x in f.fighters) and f.round == 1 and not f.rounds_fought)
check("the pane says that there is no running from the fight's first showing", first.get("no_flight") == CANT_RUN, sorted(first))
check("...the terminal's pane too", PANEL and any(CANT_RUN in s for s in PANEL[-1]), PANEL[-1:])

# ---- 2. the ways out her hunt forbids, typed
refused(w, "I run for the trees", CANT_RUN, kind="flee", target="e0")
refused(w, "I try to tame the nearest wolf", NO_WORDS, kind="tame", target="e0")
refused(w, "Easy now, wolf. Go home.", NO_WORDS, kind="talk", target="e0", approach="persuade")
refused(w, "Stand down, all of you", NO_WORDS, kind="talk", target="", approach="persuade")
w.player.party.append({"id": "h847", "name": "Bram Voss", "role": "fighter", "level": 1, "permanent": True})
w.store.save_player(w.player)
refused(w, "Keep your head down.", NO_WORDS, kind="talk", target="h847", approach="persuade")     # aimed at a hire the line does not name, no fighter here
w.player.party = []
w.store.save_player(w.player)
for kind, want in (("flee", [CANT_RUN]), ("talk", [])):
    f = w.combat.fight
    before, talked = state(f), [e.talked for e in f.enemies()]
    out = cs.service_of(w, random.Random(3)).round(f, RoundIntent(kind=kind, target="", words="Stand down, all of you"))
    check(f"the service asked for it ({kind}) in a fight that forbids it refuses: no round, no fact, no talked", out.kind == "refused" and out.notes == want
          and state(f) == before and [e.talked for e in f.enemies()] == talked, (out.kind, out.notes))

# ---- 3. lines to her in the hunt, read by engine/addressing.py
for text in ("Maren, attack the wolves!", "Maren, you finish off the wounded one, please", "Thanks Maren, attack the wolves",
             "Maren, help me! attack the wolves!", "Maren, you take the left one", "Okay Maren, kill it", "Maren, cover me",
             "Maren, get the big one", "Maren, take a breath, I've got this", "Maren, take this draught", "Maren, how many are left?",
             "Thanks Maren, nice fighting", "Maren, thanks for guarding me"):
    n = answered(w, text)                                    # (the fight's reader, had it been asked, would have made an attack of each)
    check("...and the fight's reader never read it", not since(n, "CombatIntent"), ASKED[n:])
for text in ("What now?", "which one is hurt worst?"):        # f840's rule: nobody else is here to be asked, so the reader has them as said to her
    answered(w, text, kind="talk", target=mentor.ID, approach="")
for text, why in (("I attack wolf 1, Maren, you take wolf 2", "the player's own part and words to her"),
                  ("I glance at Maren and swing at the wolf", "a line that only names her is the player's own"),
                  ("Sorry Maren, I should have attacked sooner", "words to her with a part of the player's own (f841)"),
                  ("Hey Maren take the left wolf", "no comma and nothing setting her name off: said to no one by addressing (f841)"),
                  ("Maren, watch this. Stab wolf 1.", "a clause said to no one, the player's own with no I"),
                  ("Maren, how many are left? Swing at wolf 2.", "a question to her and a deed said to no one")):
    the_readers(w, text, why)
_before, _after, _n, sh = typed(w, "I shield Maren", kind="interpose", target="")
check("a shield held over her, who stands by: she is not in this fight, by name", ground_words.say("not_in_it", name=mentor.NAME) in notes(sh), notes(sh))

# ---- 4. rule 8 (doc 45): a second character beside the first, a fighter of it
second = simlib.stood_beside(w, "second", mentor={})
second.character.name = "Oswin Hale"
f = w.combat.fight
two = combat.fighter_from_character(second.character, "second")
combat.enters(f, two)
f.players.append("second")
one = cs.service_of
def both(ws_, dice=None):                                     # the scene's fight service over two characters, as a scene holding both will
    s_ = one(ws_, dice)
    s_.characters = [ws_.player.character, second.character]
    return s_
cs.service_of = both
mine, before, sh = dict(w.player.mentor), state(f), len(SHOWN)
CHOICE[0] = {"kind": "flee", "target": "e0"}
w.combat.turn("I run", who="second")
check("rule 8: the second's flight is refused at no cost, in the pane's words", state(w.combat.fight) == before and notes(sh) == [CANT_RUN], notes(sh))
check("...and the first character's record is as it was", w.player.mentor == mine, (w.player.mentor, mine))
cs.service_of = one
del w.player_of
g.close()

# ---- 5. the troll's fight: refused before the attempt too
g, w, first = hunt("troll847", "harvest")
check("(the troll's fight, her in it)", w.combat.fight.mentor_troll and any(x.id == mentor.ID for x in w.combat.fight.allies()))
check("the troll's pane says it from its first showing", first.get("no_flight") == CANT_RUN, sorted(first))
CHOICE[0], rnd = {"kind": "flee", "target": "e1"}, w.combat.fight.round
w.combat.turn("I run", who=w.acting)
check("(f1182) told to get clear of it, to run is that: a round goes by, and they are not told that they can't", w.combat is None or w.combat.fight.round > rnd)
g.close()
g, w, first = hunt("troll847b", "harvest")
refused(w, "Back off, you brute", NO_WORDS, kind="talk", target="", approach="persuade")
g.close()


# ---- 6. fights that are not hers (none forbids fleeing): one fled, one she stands by, one with a person standing by
def plain(name, place="south_fields"):
    g = simlib.campaign(name, cls="warrior", seed=847, location=place)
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
    p0 = len(PANES)
    w.combat.show()
    w.store.save_combat(w.combat.to_json())
    return g, w, (PANES[p0] if len(PANES) > p0 else {})


g, w, pane = plain("free847")
check("a fight that allows fleeing: its pane says nothing of it", "no_flight" not in pane, pane.get("no_flight"))
p0 = len(PANES)
CHOICE[0] = {"kind": "flee", "target": "e1"}
w.turn("I run for it")
lines = [r["line"] for d in PANES[p0:] for r in d.get("recap") or []]
check("...a typed flight is tried: the flight's own line in the round's recap, whether it got away or was cut off",
      any("escapes" in s or "cut off" in s for s in lines), lines)
g.close()

# a fight that is not hers while she goes along: she stands by in it too, and a line to her is hers
g, w, pane = plain("road847")
simlib.goes_along(w)
check("(she is with the character, and no fighter of this fight)", w.mentor_beside(w.acting) and not any(x.id == mentor.ID for x in w.combat.fight.fighters))
for text in ("Maren, go for the big one!", "Maren, where did these come from?"):
    n = answered(w, text)
    check("...and the fight's reader never read it", not since(n, "CombatIntent"), ASKED[n:])
g.close()

# a person here who is not fighting: theirs, by the talk road they answer by outside a fight
g, w, pane = plain("bystander847", place="guild_house")
odo = NPC(id="odo847", name="Odo Marr", people="human", role="guild_clerk", location="guild_house", traits=[], trust=50)
w.store.save_npc(odo)
w.present, w.residents = [odo], [odo]
regard.own(odo, w.acting).name_known = True
w.store.save_npc(odo)
job = {"id": 9847, "title": "Find the clerk's lost seal", "kind": "hunt", "letter": "F", "guild": False, "issuer": odo.id,
       "issuer_name": odo.name, "count": 1, "progress": 1}
w.player.quests.append(dict(job))
w.store.save_player(w.player)
coins0 = w.player.character.coins
f = w.combat.fight
legacy0 = set(operation.legacy())


def held_still(w):
    """What a mid-fight answer may not move: goods and key items, coin, the job's hand-in, a secret (the arcs), the round, the time."""
    me = w.player
    return {"pack": sorted((i.name, i.quantity) for i in me.character.inventory), "coin": me.character.coins,
            "jobs": sorted(str(q["id"]) for q in me.quests), "arcs": json.dumps(w.store.load_arcs(), sort_keys=True, default=str),
            "round": w.combat.fight.round, "minutes": w.minutes}


def may_move(w, npc):
    """What it may move, named: facts known, the journal's clues, a situation's terms heard, offers, requests, regard, memory."""
    return {"known": list(w.player.character.knowledge), "regard": regard.of(npc, w.acting).trust,
            "memory": len(w.store.load_npc(npc.id).memories), "open": len(obligations.open_ones(w.store, "request", who=w.acting))}


still0, may0 = held_still(w), may_move(w, odo)
before, n = state(f), len(ASKED)
w.turn("Odo, get behind the counter!")
f = w.combat.fight
check("a person here who is not fighting, spoken to: theirs to answer, by the talk road outside a fight", since(n, *TALK), ASKED[n:])
check("...no round, no reading of the fight's", state(f) == before and not since(n, "CombatIntent"), (state(f), before, ASKED[n:]))
check("...and no model call inside the line's transaction (f470): every one asked outside it", set(operation.legacy()) <= legacy0
      and not [a for a in ASKED[n:] if a[1] is not None], [a for a in ASKED[n:] if a[1] is not None])
check("...and nothing changes hands mid-fight: their finished work is not handed in, no coin moves",
      any(q["id"] == job["id"] for q in w.player.quests) and w.player.character.coins == coins0, (w.player.quests[-1:], w.player.character.coins, coins0))
check("...nothing it may not move moved: goods and key items, coin, the hand-in, a secret, the round, the time", held_still(w) == still0,
      {k: (still0[k], v) for k, v in held_still(w).items() if still0[k] != v})
print("  what the answer may move, before and after:", may0, may_move(w, odo), file=sys.__stdout__)

# a person told to go, mid-fight: they go for the time the rule gives, the fight goes on, and they no longer stand by
brin = NPC(id="brin847", name="Brin Hale", people="human", role="herbalist", location="guild_house", traits=[], trust=50)
w.store.save_npc(brin)
regard.own(brin, w.acting).name_known = True
w.store.save_npc(brin)
w.present = [odo, brin]
stub.reply_extra = {"intent": "leave", "speech": "Fine. I'm going. Goodbye."}
before, n = state(w.combat.fight), len(ASKED)
w.turn("Brin, get out of here!")
stub.reply_extra = None
gone = w.store.load_npc(brin.id)
check("a person told to go mid-fight goes for the time the rule gives; the fight goes on, no round spent, and they stand by no more",
      w.combat is not None and state(w.combat.fight) == before and gone.away_until > w.minutes and "brin847" not in w.combat.bystanders(w.acting),
      (gone.away_until, w.minutes, sorted(w.combat.bystanders(w.acting)) if w.combat else None))
w.present = [odo]
for text, why in (("I glance at Odo and cut at wolf 1", "a line that only names them is the player's own"),
                  ("Odo, get down! Swing at wolf 1.", "a clause said to no one, the player's own with no I")):
    the_readers(w, text, why, kind="attack", target="e1")
# rule 2 (doc 45): the talk road (on_talk) takes no character's id and answers for the scene's own; the new code takes it for that one
# alone, so a second character's line to a townsperson is not taken by it and is read as any line was
second = simlib.stood_beside(w, "second")
regard.own(odo, "second").name_known = True
CHOICE[0] = {"kind": "attack", "target": "e1"}
n = len(ASKED)
w.combat.turn("Odo, get behind the counter!", who="second")
check("rule 2, a known fault pinned: a second character's line to a townsperson is not taken by the talk road (on_talk takes no id): "
      "it falls to the fight's reader", since(n, "CombatIntent") and not since(n, *TALK), ASKED[n:])
del w.player_of
# the fight over, the same line to them is the talk road whole: the work is handed in
w.combat = None
w.store.save_combat(None)
stub.plan = [{"kind": "talk", "target": odo.id, "speech": "get behind the counter!"}]
w.turn("Odo, get behind the counter!")
stub.plan = None
check("after the fight the same line to them hands the finished work in", not any(q["id"] == job["id"] for q in w.player.quests),
      [q["id"] for q in w.player.quests])
g.close()

SPY()
if bad:
    print(f"\n{len(bad)} FAILED", file=sys.__stdout__)
    sys.exit(1)
print("\nall passed", file=sys.__stdout__)
