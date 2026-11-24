"""(f810) The changes the fixtures' grid does not reach, each answered by a fact (engine/facts.py), proved one by one: a small fight
set up to reach the site, every fighter's state before and after it read as the inventory reads it (tools/sim/round_facts.py answer:
health to the hundredth, mana, statuses, guards, wind-ups, falls), and the fact the site writes named. The sites: mana paid in blood
(Overchannel), a spell's blood price, a relic's drain, the life a transfer heal costs, a rescue's revive, Stoneform's slowing, surprise
and its end, Plaguebearer's carried statuses, a smoldering burn, contagion; and beside them a guard set and spent, a blood-spirit's
price, mana got back (a drain rider, Pain Engine), a stagger breaking a wind-up and a gathering, a gathering begun, kept and
released, a counter readied, lapsed and spent. And: a control that lands is told as landed and one a stage refuses only as refused,
word for word; an echo writes no ability fact and leaves the first cast's as it was (f817: its words ride an effect fact of its own); a
status put on is gained once, refreshed when what is worn changes, and nothing when nothing does (f817: but when its site has words,
an `unchanged` fact with no figures carries them, so the log holds no line without a fact).
Run: python tools/sim/round_facts_sites_810_test.py"""
import random
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
sys.path.insert(0, "tools/sim")
import simlib
simlib.install(simlib.Stub("warrior", 1))
import round_facts
from engine import battlefield as bf, battlefield_builder as bb, combat, combat_perks, healing, relics, spellcraft as SC
from engine import effects as fx
from engine.combat import Move

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def player(*mechs, hp=400, mana=10**4, **kw):
    attrs = {a: 12 for a in combat.ATTRIBUTES}
    attrs["intelligence"] = attrs["wisdom"] = 16
    legendary = {m[0]: m[1] for m in mechs if isinstance(m, tuple)} | {m: 1 for m in mechs if isinstance(m, str)}
    kw.setdefault("weapon_damage", 12)
    return combat.Fighter(id="player", name="you", side="player", level=5, attrs=attrs, hp=hp, max_hp=hp, stamina=300, max_stamina=300,
                          mana=mana, max_mana=max(mana, 100), hold=2, legendary=legendary,
                          mech_names={k: k.replace("_", " ").title() for k in legendary}, **kw)


def ally(fid="ally_h", name="Tam", hp=200):
    return combat.Fighter(id=fid, name=name, side="ally", level=5, attrs={a: 12 for a in combat.ATTRIBUTES}, hp=hp, max_hp=hp,
                          weapon_damage=8, ally_role="fighter", hold=1)


def foe(i=1, hp=10**6, **kw):
    kw.setdefault("behaviors", {"fearless": 1})
    return combat.Fighter(id=f"e{i}", name=f"foe {i}", side="enemy", level=5, attrs={a: 10 for a in combat.ATTRIBUTES}, hp=hp, max_hp=hp,
                          weapon_damage=8, **kw)


def fight(*fs):
    f = combat.Combat(fighters=list(fs), record=True)
    f.battlefield = bb.duel_ground()
    bf.place_fighters(f)
    combat.fight_key(f)
    return f


def spell(name, element, expression=None, tier="moderate", **kw):
    return Move(id=name.lower().replace(" ", "_"), name=name, effect="damage", tier=tier, reach="ranged", resource="mana",
                attribute="intelligence", element=element, expressions=[expression] if expression else [], **kw)


rng = random.Random(7)


def site(name, f, run, want):
    """Run the site; every change answered; the fact it writes there (want: kind, result, and a test on the fact)."""
    before, n0 = round_facts.snap(f), f.fact_seq
    run()
    new = [x for x in f.facts if x.n > n0]
    left = round_facts.answer(before, round_facts.snap(f), new, "")
    kind, result, test = want
    hit = [x for x in new if x.kind == kind and x.result == result and test(x)]
    check(f"{name}: every change is answered by a fact", not left, left)
    check(f"{name}: ...and the site's own fact is there ({kind}, {result})", bool(hit), [(x.kind, x.result, x.what, x.figures) for x in new])
    return hit[0] if hit else None


# ---- Overchannel: mana paid in blood
fire = spell("Firebolt", "fire")
p = player(("overchannel", 2), mana=0, moves=[fire])
f = fight(p, foe(1))
x = site("Overchannel", f, lambda: combat.act_ability(f, p, fire, f.get("e1"), rng),
         ("ability", "used", lambda x: x.figures.get("paid_hp", 0) < 0 and "in blood (Overchannel)" in x.line))

# ---- a spell's blood price
p = player()
e = foe(1)
f = fight(p, e)


def blood_price():
    p.hit_element = p.element = "necrotic"
    p.counters["last_outcome"], p.counters["last_hit"] = "hit", 100
    p.casting = {"exprs": ["blood_price"], "tier": "moderate", "name": "blood_price", "once": []}
    try:
        SC.on_hit(f, p, e, 100, rng)
    finally:
        SC.end(p)


site("Blood Price", f, blood_price, ("harm", "dealt", lambda x: x.what == "blood_price" and x.on == "player" and x.figures["hp"] < 0))

# ---- a relic's drain, and a collapse that spends the pools
p = player()
f = fight(p, foe(1))
fx.put_buff(p, "relic_test", {"rounds": 1, "mech": {}, "drain": 5, "collapse": "spent", "name": "Bloodstone", "kind": "relic_buff"})
site("a relic's drain", f, lambda: relics.tick(f, p), ("harm", "dealt", lambda x: x.what == "relic_drain" and x.figures["hp"] == -20))
check("...and the collapse that spends the mana is its fact", any(x.what == "relic_spent" and x.figures.get("mana", 0) < 0 for x in f.facts),
      [(x.what, x.figures) for x in f.facts])


def heal(form, tier="moderate"):
    return Move(id=f"h_{form}", name=f"{form.title()} Prayer", effect="healing", tier=tier, reach="extended", resource="mana",
                attribute="wisdom", heal_form=form)


# ---- a transfer heal's cost
p, t = player(), ally()
t.hp = 50
f = fight(p, t, foe(1))
site("a transfer's cost", f, lambda: combat.act_ability(f, p, heal("transfer"), None, rng, give=[t]),
     ("harm", "dealt", lambda x: x.what == "transfer" and x.on == "player" and x.figures["hp"] < 0))
check("...and the heal it buys, and the ability's line on its own fact",
      any(x.kind == "heal" and x.on == t.id for x in f.facts) and any(x.kind == "ability" and "of their own life" in x.line for x in f.facts),
      [(x.kind, x.on, x.line) for x in f.facts])

# ---- a rescue's revive, the statuses it lifts
p, t = player(), ally()
f = fight(p, t, foe(1))
fx.put_status(t, "poisoned", 3)
t.hp = 0
site("a rescue", f, lambda: combat.act_ability(f, p, heal("rescue", "heavy"), None, rng, give=[t]),
     ("heal", "restored", lambda x: x.why == "revive" and x.on == t.id and x.figures["hp"] > 0))
check("...and the status the rising lifts is lost, its fact", any(x.kind == "status" and x.result == "lost" and x.what == "poisoned" for x in f.facts))

# ---- Stoneform's slowing
p = player()
f = fight(p, foe(1))
stone = Move(id="stone", name="Hide of Stone", effect="buff", tier="light", reach="self", resource="mana", buff="stoneform")
site("Stoneform", f, lambda: combat.act_ability(f, p, stone, None, rng),
     ("status", "gained", lambda x: x.what == "slowed" and x.why == "stoneform"))

# ---- surprise, and its end at the foe's turn
p = player()
e = foe(1)
f = fight(p, e)
site("surprise", f, lambda: combat.surprise(f), ("status", "gained", lambda x: x.what == "unaware" and x.on == "e1"))
site("...caught unaware", f, lambda: combat.enemy_turn(f, e, rng), ("turn_lost", "lost", lambda x: x.why == "unaware" and x.line.endswith("is caught unaware")))

# ---- Plaguebearer: carried on to the nearest
p = player("plaguebearer", weapon_damage=10**5)
f = fight(p, foe(1, hp=20), foe(2, hp=10**6))
fx.put_status(f.get("e1"), "poisoned", 3)


def strike_down():
    while f.get("e1").alive:
        combat.act_attack(f, p, f.get("e1"), rng)


site("Plaguebearer", f, strike_down,
     ("status", "gained", lambda x: x.why == "plaguebearer" and x.on == "e2"))

# ---- smolder: a long, low burn
p, e = player(), foe(1)
f = fight(p, e)


def smolder():
    p.hit_element = p.element = "fire"
    p.counters["last_outcome"], p.counters["last_hit"] = "hit", 100
    p.casting = {"exprs": ["smolder"], "tier": "moderate", "name": "smolder", "once": []}
    try:
        SC.on_hit(f, p, e, 100, rng)
    finally:
        SC.end(p)


site("smolder", f, smolder, ("status", "refreshed", lambda x: x.what == "burning" and x.why == "smolder"))

# ---- contagion: the poison of the dead spreads
p, e1, e2 = player(), foe(1), foe(2)
f = fight(p, e1, e2)
for x_ in (e1, e2):
    x_.zone_id = p.zone_id
combat.add_status(f, e1, "poisoned", 3, p)
e1.counters["contagion"] = 1
e1.hp = 0                                              # the death itself is the fall step's; here, what follows it


def contagion():
    SC.on_death(f, e1, p)


site("contagion", f, contagion, ("status", "gained", lambda x: x.why == "contagion" and x.on == "e2"))

# ---- beside them: a guard stripped, a blood-spirit's price, a relic's mana, a stagger breaking a wind-up
p, e = player(), foe(1)
f = fight(p, e)
combat.act_defend(f, e)
check("a guard set is its fact", any(x.kind == "guard" and x.result == "defend" and x.by == "e1" for x in f.facts))
before, n0 = round_facts.snap(f), f.fact_seq
combat.start_turn(e, f, rng)
check("...and spent at its own next turn, its fact", any(x.kind == "guard" and x.result == "spent" and x.n > n0 for x in f.facts)
      and not round_facts.answer(before, round_facts.snap(f), [x for x in f.facts if x.n > n0], ""))
p = player("blood_summons")
f = fight(p, foe(1))
summon = Move(id="call", name="Call", effect="summon", tier="light", reach="self", resource="mana", summon_form="striker")
site("a blood-spirit's price", f, lambda: combat_perks.blood_summon(f, p, summon, rng),
     ("harm", "dealt", lambda x: x.what == "blood_summons" and "(Blood Summons)" in x.line))
p = player(mana=10)
p.max_mana = 100
f = fight(p, foe(1))
site("mana got back", f, lambda: combat.gain_mana(f, p, 30, "soul_harvest"), ("heal", "restored", lambda x: x.figures.get("mana") == 30))

# ---- a control that lands, and one a stage refuses: what the narrator is told and the log hold their words, the facts beside them
def control_case(legendary):
    attrs = {a: 12 for a in combat.ATTRIBUTES}
    attrs["charisma"] = 20
    p_ = combat.Fighter(id="player", name="you", side="player", level=5, attrs=dict(attrs), hp=400, max_hp=400, stamina=300, max_stamina=300,
                        mana=500, max_mana=500, weapon_damage=10, hold=2)
    e_ = combat.Fighter(id="e1", name="foe 1", side="enemy", level=5, attrs=dict(attrs), hp=400, max_hp=400, stamina=300, max_stamina=300,
                        mana=500, max_mana=500, weapon_damage=10, hold=2, legendary=dict(legendary), mech_names={"iron_will": "Iron Will"},
                        behaviors={"fearless": 1})
    f_ = combat.Combat(fighters=[p_, e_], record=True)
    f_.battlefield = bb.duel_ground()
    bf.place_fighters(f_)
    combat.fight_key(f_)
    return f_, p_, e_


def daze():
    return Move(id="daze", name="Dazing Shout", effect="influence", tier="moderate", reach="ranged", resource="mana", attribute="charisma")


f, p, e = control_case({})
combat.act_ability(f, p, daze(), e, random.Random(0))
check("a control that lands is told as landed: the narrator's words and the log's, word for word",
      f.story == ["You unleash Dazing Shout on the first foe, and the first foe falters, gripped by fear"]
      and f.log == ["you uses Dazing Shout on foe 1: frightened"] and e.statuses == {"frightened": 2}, (f.story, f.log))
check("...and its ability fact is used, the log's line on it", any(x.kind == "ability" and x.result == "used" and x.line == f.log[0] for x in f.facts))
f, p, e = control_case({"iron_will": 1})
combat.act_ability(f, p, daze(), e, random.Random(0))
check("a control a stage refuses is told as refused: only the refusal, never the landing",
      f.story == ["The first foe shrugs it off as if it were nothing, and the effort sharpens the first foe's resolve (Iron Will)"]
      and f.log == ["foe 1 shrugs it off (Iron Will)"] and not e.statuses, (f.story, f.log))
check("...and its ability fact is refused, the stage's fact beside it",
      any(x.kind == "ability" and x.result == "refused" for x in f.facts) and any(x.kind == "status" and x.why == "iron_will" for x in f.facts))

# ---- an echo writes no ability fact, so what befalls it never rewrites the first cast's
found = None
for seed in range(400):
    f, p, e = control_case({})
    combat.act_ability(f, p, daze(), e, random.Random(0))
    first = next((x for x in f.facts if x.kind == "ability"), None)
    before = (first.result, first.line, dict(first.figures))
    n0, log0 = f.fact_seq, len(f.log)
    combat.act_ability(f, p, daze(), e, random.Random(seed), echo=True)
    if any("resisted" in ln for ln in f.log[log0:]):
        found = (first, before, n0, f)
        break
check("(an echo that is resisted was found)", found is not None)
if found:
    first, before, n0, f = found
    check("an echoed control that is resisted leaves the first cast's fact as it landed, and writes no ability fact of its own",
          (first.result, first.line, dict(first.figures)) == before and not any(x.kind == "ability" and x.n > n0 for x in f.facts),
          (first.result, first.line))
    words = [x for x in f.facts if x.n > n0 and x.line and "resisted" in x.line]
    check("...its words are on an effect fact of its own (f817): resisted, as it was, what the ability, why echo, no cost figures",
          len(words) == 1 and (words[0].kind, words[0].result, words[0].what, words[0].why, words[0].figures) == ("effect", "resisted", daze().id, "echo", {}),
          [(x.kind, x.result, x.what, x.why, x.figures) for x in words])

# ---- a status put on past the stages: gained once, refreshed when what is worn changes, nothing when nothing does
p, e = player(), foe(1)
f = fight(p, e)
fx.put_raw(f, e, "slowed", 2, p, "test")
fx.put_raw(f, e, "slowed", 2, p, "test")
fx.put_raw(f, e, "slowed", 3, p, "test")
got = [(x.result, x.figures.get("rounds")) for x in f.facts if x.kind == "status" and x.what == "slowed"]
check("put on: gained when new, nothing when unchanged, refreshed when longer", got == [("gained", 2.0), ("refreshed", 3.0)], got)
n0, log0 = f.fact_seq, len(f.log)
took = combat.add_status(f, e, "slowed", 3, p)
check("(f817) landed as it was worn with no words: no fact, no line", took and f.fact_seq == n0 and len(f.log) == log0, (took, f.facts[-1:]))
took = combat.add_status(f, e, "slowed", 3, p, line="foe 1 is slowed")
new = [x for x in f.facts if x.n > n0]
check("(f817) ...and with its site's words: one `unchanged` fact, by its source, no figures, carrying them, the log's line",
      took and [(x.kind, x.result, x.what, x.by, x.figures, x.line) for x in new] == [("status", "unchanged", "slowed", "player", {}, "foe 1 is slowed")]
      and f.log[log0:] == ["foe 1 is slowed"], [(x.kind, x.result, x.figures, x.line) for x in new])
p, e = player(), foe(1)
f = fight(p, e)
p.hit_element = p.element = "fire"
p.counters["last_outcome"], p.counters["last_hit"] = "hit", 100
p.casting = {"exprs": ["smolder"], "tier": "moderate", "name": "smolder", "once": []}
try:
    SC.on_hit(f, p, e, 100, rng)
finally:
    SC.end(p)
gained = [x for x in f.facts if x.kind == "status" and x.what == "burning" and x.result == "gained"]
check("smolder: the burn is gained once, never twice", len(gained) == 1 and "burning" in e.statuses,
      [(x.result, x.why) for x in f.facts if x.what == "burning"])

# ---- the drain rider's mana, at its own site
p = player(mana=10)
p.max_mana = 200
e = foe(1)
f = fight(p, e)
drainer = Move(id="sap", name="Sapping Cut", effect="damage", tier="moderate", reach="melee", resource="stamina", rider="drain")
site("the drain rider", f, lambda: combat.apply_rider(f, p, e, drainer, rng),
     ("heal", "restored", lambda x: x.what == "drain" and x.figures.get("mana", 0) > 0))

# ---- mana got back at a real site: pain turned to power
p = player("pain_engine", mana=10)
p.max_mana = 200
f = fight(p, foe(1))
site("Pain Engine", f, lambda: combat_perks.after_damage(f, p, 40, f.get("e1")),
     ("heal", "restored", lambda x: x.what == "pain_engine" and x.figures.get("mana", 0) > 0))

# ---- a stagger breaks a wind-up and a gathering
from engine import martial, spellcraft
p, e = player(weapon_damage=40), foe(1)
f = fight(p, e)
e.winding = {"target": "player", "round": f.round}
e.charging = {"move": {"id": "big"}, "left": 1, "round": f.round}
stagger = Move(id="stag", name="Staggering Blow", effect="damage", tier="moderate", reach="melee", resource="stamina", maneuver="stagger")
site("a stagger", f, lambda: martial.maneuver(f, p, e, stagger, rng), ("winding", "interrupted", lambda x: x.why == "stagger" and x.by == "e1"))
check("...and the gathering it broke is its fact", any(x.kind == "charging" and x.result == "broken" and x.why == "stagger" for x in f.facts))

# ---- a gathering begun, kept, released; a counter readied, lapsed, spent
p, e = player(), foe(1)
f = fight(p, e)
slow = spell("Long Fire", "fire", cast_turns=3)
site("a gathering begun", f, lambda: spellcraft.wind_up(f, p, slow, e), ("charging", "begun", lambda x: x.what == "long_fire"))
site("...kept", f, lambda: spellcraft.release(f, p, rng), ("charging", "kept", lambda x: True))
site("...released", f, lambda: spellcraft.release(f, p, rng), ("charging", "released", lambda x: x.on == "e1"))
p, e = player(), foe(1)
f = fight(p, e)
waiting = Move(id="ward_cut", name="Waiting Blade", effect="damage", tier="moderate", reach="melee", resource="stamina", martial_form="counter")
site("a counter readied", f, lambda: martial.ready_counter(f, p, waiting), ("counter", "readied", lambda x: x.what == "ward_cut"))
site("...lapsed at its next turn", f, lambda: combat.start_turn(p, f, rng), ("counter", "lapsed", lambda x: True))
martial.ready_counter(f, p, waiting)
bf.engage(f, p, e)
site("...spent on a blow", f, lambda: martial.strike_back(f, p, e, rng), ("counter", "spent", lambda x: x.on == "e1"))

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
