"""(f838) A fight never asks the model to tell a round in which nothing happened (doc 42 step 1h, row H5; docs/design/46 section A).
Found in a blind play: "use Artisan's Slip" in the wolf fight was a movement the fight refused (the wolf was not behind any guard); the
refusal was the player's note, the action stayed theirs, and the round's telling was still asked for, with the player's words and an
empty EVENTS list, and the model wrote a whole round of bites that never happened.
Held here: movement refusals on the free road (a movement used alone), the plain interpose refused before the round, and rounds
that did something, each read from the one list the telling's EVENTS are built from:
- the finding case, through the whole line: a movement refused because the foe is already in reach asks for no telling, its reason is
  on the page, the foes do not act, and the action is still the player's to take;
- another kind in another fight: a movement refused for its cost, and one refused because nothing is fighting the player, against
  bandits: the same four things;
- a movement that did something (a pull free of a bandit) is told as before, its line among the EVENTS, and costs no round;
- a full round is told as before;
- an interpose with no ally in reach is refused before the round in Shield Ally's words: no round, no telling, the action still the
  player's; one with an ally in reach plays its round and is told as before;
- a second character's fighter, by its id: their refused movement and their refused interpose cost them no round, and the reason
  is theirs.
Run: python tools/sim/empty_round_838_test.py"""
import random
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 838)
simlib.install(stub)
SHOWN = simlib.quiet_console()
from engine import battlefield as bf, battlefield_builder as bb, combat as C, movement                # noqa: E402
from engine.combat import Move                                                                     # noqa: E402
from scenes import combat_scene as cs                                                              # noqa: E402
from services.fight import FightSpec, RoundIntent                                                  # noqa: E402
from ui import console                                                                             # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


TOLD = []                                                    # every fight round's telling asked of the model, as it was sent
real = simlib.below()


def chat(**k):
    said = k["messages"][-1]["content"]
    if "THE PLAYER SAID:" in said and "\nEVENTS:" in said:
        TOLD.append(said)
    return real.chat(**k)


SPY = simlib.stand_in(chat=chat, embed=None)
console.put("combat_state", lambda data: False)
console.put("combat_panel", lambda lines: None)


def mobility(mid: str, name: str, kind: str) -> Move:
    return Move(id=mid, name=name, effect="mobility", tier="light", reach="self", resource="stamina", movement=kind,
                cooldown=movement.KINDS[kind]["cooldown"])


def events_of(req: str) -> list:
    return [ln for ln in req.split("\nEVENTS:", 1)[1].split("\n\n", 1)[0].splitlines() if ln.strip()]


def notes_since(n: int) -> list:
    return [t for kind, t in SHOWN[n:] if kind == "note"]


def foes_still(f, hp: dict) -> bool:
    return all(e.hp == hp[e.id] for e in f.fighters if e.side == "enemy")


# ---- the finding case, through the whole line: Artisan's Slip on a wolf already in reach
game = simlib.campaign("empty_round_838", cls="warrior", seed=838, location="south_fields")
ws, store = game.scene, game.store
ws.enter("south_fields")
wolf = ws.world.bestiary["wolf"]
foes = [C.fighter_from_creature(wolf, 1, "normal", f"e{i}", f"wolf {i}", "near") for i in (1, 2)]
for e in foes:
    e.hp = e.max_hp = 600                                     # the fight lasts
    e.behaviors["fearless"] = 1
fight, _ = cs.service_of(ws, random.Random(7)).begin(FightSpec(creature=wolf, enemies=foes, battlefield=bb.duel_ground(),
                                                                place="the test ground"))
ws.combat = cs.CombatScene(ws, fight, wolf.name)
check("the wolf fight is on", ws.combat is not None and not ws.combat.fight.over, ws.combat)
f = ws.combat.fight
me = f.player
slip = mobility("artisan_s_slip", "Artisan's Slip", "breach")
me.moves.append(slip)
me.stamina = me.max_stamina = 10**4
bf.engage(f, f.get("e1"), me)
store.save_combat(ws.combat.to_json())                        # the row the next line resumes from
stub.a_CombatIntent = lambda u, k: {"kind": "ability", "ability": "artisan_s_slip", "target": "e1"}
told0, shown0, round0 = len(TOLD), len(SHOWN), f.round
hp0 = {e.id: e.hp for e in f.fighters}
stood = ws.turn("use Artisan's Slip")
f = ws.combat.fight
me = f.player
said = notes_since(shown0)
check("a movement refused because the wolf is in reach asks the model for no telling", stood is True and len(TOLD) == told0,
      (stood, TOLD[told0:]))
check("...its reason is on the page", any("not behind any guard" in s and "Artisan's Slip" in s for s in said), SHOWN[shown0:])
check("...the wolves did not act: no round passed, no one hurt", f.round == round0 and foes_still(f, hp0) and me.hp == hp0[me.id],
      (f.round, round0, me.hp, hp0))
check("...and the action is still the player's to take", me.counters.get("acting_again") == 1, me.counters)
check("...and nothing but the notes reached the page: no passage, no stand-in", not [t for k, t in SHOWN[shown0:] if k == "narrate"],
      SHOWN[shown0:])

# ---- a full round, the same fight: told as before
stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e1"}
told0, round0 = len(TOLD), f.round
stood = ws.turn("I bite back at wolf 1.")
check("a full round after it is played and told, its EVENTS the round's own", stood is True and ws.combat.fight.round == round0 + 1
      and len(TOLD) == told0 + 1 and events_of(TOLD[-1]), (stood, ws.combat.fight.round, round0, TOLD[told0:]))
game.close()

# ---- another kind in another fight: bandits, a movement refused for its cost and one refused for want of anyone on the player
game = simlib.campaign("empty_round_838b", cls="warrior", seed=8381, location="south_fields")
ws = game.scene
ws.enter("south_fields")
c1 = ws.player.character
c2, _ = simlib.make_character("mage", random.Random(5))
c2.id, c2.name = "p2", "Second"
svc = cs.service_of(ws, random.Random(11))
svc.characters = [c1, c2]
bandit = ws.world.bestiary["bandit"]
foes = [C.fighter_from_creature(bandit, 1, "normal", f"e{i}", f"bandit {i}", "near") for i in (1, 2)]
for e in foes:
    e.hp = e.max_hp = 600
    e.behaviors["fearless"] = 1
fight, _ = svc.begin(FightSpec(creature=bandit, enemies=foes, battlefield=bb.duel_ground(), place="the test ground"))
sc = cs.CombatScene(ws, fight, bandit.name)
ws.combat = sc
sc.finish = lambda: None
me = fight.player
me.moves += [mobility("quick_dash", "Quick Dash", "breach"), mobility("slip_free", "Slip Free", "shift")]
me.stamina = me.max_stamina = 10**4
for e in fight.enemies():
    bf.release(fight, e)


def refused(words: str, intent: dict, why) -> None:
    stub.a_CombatIntent = lambda u, k: intent
    t0, s0, r0 = len(TOLD), len(SHOWN), fight.round
    hp = {e.id: e.hp for e in fight.fighters}
    me.counters.pop("acting_again", None)
    sc.turn(words)
    said = notes_since(s0)
    check(f"{words!r}: no telling is asked", len(TOLD) == t0, TOLD[t0:])
    check("...its reason is on the page", any(why(s) for s in said), SHOWN[s0:])
    check("...the bandits did not act", fight.round == r0 and foes_still(fight, hp) and me.hp == hp[me.id], (fight.round, r0))
    check("...the action is still the player's", me.counters.get("acting_again") == 1, me.counters)


me.stamina = 0                                                # a movement the player cannot pay for
refused("I dash at bandit 1", {"kind": "ability", "ability": "quick_dash", "target": "e1"},
        lambda s: s == "Not enough stamina for Quick Dash.")
me.stamina = 10**4
refused("I slip free", {"kind": "ability", "ability": "slip_free", "target": "e1"},
        lambda s: s.startswith("Nothing is fighting you"))

# ---- a movement that did something: told as before, with its line among the EVENTS, and no round passes
bf.engage(fight, fight.get("e1"), me)
me.cooldowns.pop("slip_free", None)
me.counters.pop("acting_again", None)
me.counters.pop("moved_round", None)
stub.a_CombatIntent = lambda u, k: {"kind": "ability", "ability": "slip_free", "target": "e2"}
t0, r0 = len(TOLD), fight.round
hp = {e.id: e.hp for e in fight.fighters}
sc.turn("I slip free of bandit 1 and turn on bandit 2")
check("a movement that did something is told as before, its line among the EVENTS", len(TOLD) == t0 + 1
      and any("Slip Free" in ev for ev in events_of(TOLD[-1])), TOLD[t0:])
check("...and costs no round: the bandits did not act, the action is still the player's", fight.round == r0 and foes_still(fight, hp)
      and me.counters.get("acting_again") == 1, (fight.round, r0, me.counters))

# ---- a full round in the bandit fight: told as before
stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e2"}
t0, r0 = len(TOLD), fight.round
sc.turn("I cut at bandit 2")
check("a full round is played and told as before", fight.round == r0 + 1 and len(TOLD) == t0 + 1 and events_of(TOLD[-1]),
      (fight.round, r0, TOLD[t0:]))

# ---- an interpose with no ally in reach: refused before the round, in Shield Ally's words
SHIELD_LINE = "No ally is near enough to shield."
stub.a_CombatIntent = lambda u, k: {"kind": "interpose"}
t0, s0, r0 = len(TOLD), len(SHOWN), fight.round
hp = {e.id: e.hp for e in fight.fighters}
log0 = list(fight.log)
sc.turn("I put myself between my friend and the bandits")
check("an interpose with nobody to shield is refused in Shield Ally's words", notes_since(s0) == [SHIELD_LINE], SHOWN[s0:])
check("...no telling is asked", len(TOLD) == t0, TOLD[t0:])
check("...no round passed: the bandits did not act, nobody was hurt", fight.round == r0 and foes_still(fight, hp)
      and fight.player.hp == hp[fight.player.id] and fight.log == log0, (fight.round, r0))
stub.a_CombatIntent = lambda u, k: {"kind": "attack", "target": "e2"}
sc.turn("I cut at bandit 2")
check("...and the action is still the player's: the next line is the round's", fight.round == r0 + 1 and len(TOLD) == t0 + 1,
      (fight.round, r0))

# ---- the second character's fighter, by its id (doc 45 rule 8): their refused movement is theirs and costs them no round
# (f838) the telling half is checked at the service: the scene's act builds its RoundIntent with no actor (services/fight.py
# RoundIntent.of), so the scene half waits on an actor reaching act.
second = fight.get("p2")
check("the second character fights as their own fighter", second is not None and second is not fight.player, second)
second.moves.append(mobility("second_dash", "Second Dash", "breach"))
second.stamina = second.max_stamina = 10**4
for e in fight.enemies():
    bf.release(fight, e)
bf.engage(fight, fight.get("e1"), second)
first0 = dict(fight.player.counters)
r0, t0 = fight.round, len(TOLD)
hp = {e.id: e.hp for e in fight.fighters}
out = svc.round(fight, RoundIntent(kind="ability", ability="second_dash", target="e1", actor="p2", words="I dash at bandit 1"))
check("a second character's refused movement costs them no round and its reason is theirs",
      out.kind == "free" and any("not behind any guard" in n and "Second Dash" in n for n in out.notes) and fight.round == r0
      and foes_still(fight, hp), (out.kind, out.notes, fight.round, r0))
check("...the action is still the second's, and the first character's turn is untouched",
      second.counters.get("acting_again") == 1 and dict(fight.player.counters) == first0, (second.counters, fight.player.counters, first0))
sc.narrate_round("I dash at bandit 1")
check("...and the round that holds nothing of theirs asks the model for no telling", len(TOLD) == t0, TOLD[t0:])
r0 = fight.round
hp = {e.id: e.hp for e in fight.fighters}
out = svc.round(fight, RoundIntent(kind="interpose", actor="p2", words="I shield my friend"))
check("a second character's interpose with nobody to shield is refused by their id, in Shield Ally's words, and costs no round",
      out.kind == "refused" and out.notes == [SHIELD_LINE] and fight.round == r0 and foes_still(fight, hp), (out.kind, out.notes))

# ---- an interpose with an ally in reach: the round is played and told as before
jorn = C.Fighter(id="ally_jorn", name="Jorn", side="ally", level=3, attrs={a: 10 for a in C.ATTRIBUTES}, hp=300, max_hp=300,
                 ally_role="fighter", zone_id=fight.player.zone_id, row="front")
fight.fighters.append(jorn)
second.counters.pop("acting_again", None)
fight.player.counters.pop("acting_again", None)
stub.a_CombatIntent = lambda u, k: {"kind": "interpose", "target": "ally_jorn"}
t0, s0, r0 = len(TOLD), len(SHOWN), fight.round
sc.turn("I step in front of Jorn")
check("an interpose with an ally in reach plays its round and is told as before", fight.player.covering == "ally_jorn"
      and fight.round == r0 + 1 and len(TOLD) == t0 + 1 and any("Jorn" in ev for ev in events_of(TOLD[-1]))
      and SHIELD_LINE not in notes_since(s0), (fight.player.covering, fight.round, r0, TOLD[t0:]))

# ---- on ground of two zones: an interpose naming no one is for an ally in reach, the most hurt of those; a named one far is refused
from engine.battlefield import Battlefield, BattleEdge, BattleZone                                 # noqa: E402
two = Battlefield(zones={"z1": BattleZone(id="z1", name="the road", tags=["open"]),
                         "z2": BattleZone(id="z2", name="the ditch", tags=["cover"])},
                  edges=[BattleEdge(a="z1", b="z2", tags=["open"])], start="z1")
foes = [C.fighter_from_creature(bandit, 1, "normal", f"e{i}", f"bandit {i}", "near") for i in (1, 2)]
for e in foes:
    e.hp = e.max_hp = 600
    e.behaviors["fearless"] = 1
svc = cs.service_of(ws, random.Random(12))
fight, _ = svc.begin(FightSpec(creature=bandit, enemies=foes, battlefield=two, place="the test road"))
sc = cs.CombatScene(ws, fight, bandit.name)
ws.combat = sc
sc.finish = lambda: None
here = fight.player.zone_id
there = next(z for z in fight.battlefield.zones if z != here)
jorn = C.Fighter(id="ally_jorn", name="Jorn", side="ally", level=3, attrs={a: 10 for a in C.ATTRIBUTES}, hp=300, max_hp=300,
                 ally_role="fighter", zone_id=here, row="front")
bryn = C.Fighter(id="ally_bryn", name="Bryn", side="ally", level=3, attrs={a: 10 for a in C.ATTRIBUTES}, hp=30, max_hp=300,
                 ally_role="fighter", zone_id=there, row="front")
fight.fighters += [jorn, bryn]


def interpose(words: str, intent: dict):
    stub.a_CombatIntent = lambda u, k: intent
    t0, s0, r0 = len(TOLD), len(SHOWN), fight.round
    fight.player.covering = ""
    sc.turn(words)
    return notes_since(s0), fight.round - r0, TOLD[t0:]


said, rounds, told = interpose("I cover my friends", {"kind": "interpose"})
check("an interpose naming no one, the most hurt ally far and another beside the player: the one beside is covered, not refused",
      SHIELD_LINE not in said and fight.player.covering == "ally_jorn", (said, fight.player.covering))
check("...and its round is played and told", rounds == 1 and len(told) == 1 and any("Jorn" in ev for ev in events_of(told[0])),
      (rounds, told))
jorn.zone_id, bryn.zone_id = here, there                    # where they stood: the round let Bryn come up
said, rounds, told = interpose("I run to cover Bryn", {"kind": "interpose", "target": "ally_bryn"})
check("an interpose naming an ally who is far, another beside the player, is refused honestly: no round, no telling",
      said == [SHIELD_LINE] and rounds == 0 and not told and not fight.player.covering, (said, rounds, told))
jorn.zone_id = bryn.zone_id = there
said, rounds, told = interpose("I cover my friends", {"kind": "interpose"})
check("an interpose naming no one with every ally far is refused: no round, no telling", said == [SHIELD_LINE] and rounds == 0
      and not told and not fight.player.covering, (said, rounds, told))

game.close()
SPY()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
