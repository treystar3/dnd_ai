"""(f916) A named ability is the fight's first blow. Found in the owner's phone play of 2026-12-10 (docs/design/84 B3): "I slowly raise
my wand and cast lingering smolder attacking before they're ready to respond", at two harpies in sight, was read as an attack naming the
spell. The fight began with no first blow, both harpies acted, and the spell went off only on the next line: the attack handler used an
opener only when another handler passed one, and the reading's own ability was dropped.
Held here, on cases other than the one that found it: an attack naming an ability looks it up as the ability path does, through the
same helper; a fighting ability is the first blow of the fight it starts (Volley at wolves in sight, read as the encounter reader reads
it; Hunter's Step, a fighting ability that is no blow, too); the hunt for a creature not in view (hunt_named) opens with it; a buff named
with an attack goes up as the fight begins, with no blow made for it; an ability in the book but not brought is refused as the ability
path refuses it, where a fight would begin (in sight, or before a hunt searches), no fight begins, and no time, health, stamina or mana
is spent; with nothing to fight the attack says so as before, never the book's refusal; a word that is no ability of theirs ("bow"),
or an ability no fight uses, leaves the attack as asked, with no opener; one used in and out of a fight opens it only when it strikes
(a dart does, a salve does not); the ability path still refuses an ability in the book and one not known with the same words; and for
a second character the lookup, the readied buff and the opener of an attack run for her are hers, with what the fight does not yet
give her pinned as known.
Run: python tools/sim/attack_ability_916_test.py"""
import sys
from unittest.mock import PropertyMock, patch
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("ranger", 916)
simlib.install(stub)
simlib.quiet_console()
from core.models import Ability
from engine import combat, encounters, loadout
from llm.contracts import ActionIntent as A
from scenes.combat_scene import CombatScene
from ui import console

notes = []                     # every note the player is shown
_note = console.now("note")
console.put("note", lambda t, *a, **k: (notes.append(t), _note(t, *a, **k))[1])

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


first = []                     # the ability each fight turn was made to open with (None: the player's own next line)
real_turn = CombatScene.turn
CombatScene.turn = lambda self, text, forced=None, **k: first.append(getattr(forced, "ability", None)) or real_turn(self, text, forced=forced, **k)


def fresh(name):
    g = simlib.campaign(name, cls="ranger", seed=31, minutes=60, location="greywood")
    w = g.scene
    w.opening()
    said = []
    real = w.refuse
    w.refuse = lambda say, *a, **k: (said.append(say), real(say, *a, **k))[1]
    w.player_of(w.acting).character.stamina = w.player_of(w.acting).character.mana = 10**5
    return g, w, said


def sight(w, cid, n=2):
    """A group of `n` of this creature in sight, each living through a first blow so the fight can be looked at."""
    cr = w.world.bestiary[cid]
    foes = [combat.fighter_from_creature(cr, 1, "normal", f"e{i + 1}", cr.name, "far") for i in range(n)]
    for f in foes:
        f.hp = f.max_hp = 10**6
    w.keep_quarry(w.acting, "sight", cr, foes)
    w.store.save_player(w.player_of(w.acting))
    return foes


def play(w, words, **step):
    stub.plan = [step]
    first.clear()
    w.turn(words)


def state(w) -> tuple:
    """What a refused step must leave as it was: the clock, and the acting character's health, stamina and mana."""
    from engine import pools
    c = w.player_of(w.acting).character
    return (w.minutes,) + tuple(round(pools.current(c, p), 3) for p in ("health", "stamina", "mana"))


def opened(w) -> tuple:
    """The fight's first act, from its own record: (round, whose, which ability), or () with no fight or no act."""
    f = w.combat.fight if w.combat is not None else None
    acts = [(x.round, x.by, x.what) for x in (f.facts if f is not None else []) if x.kind in ("ability", "blow")]
    return acts[0] if acts else ()


# ---- a fighting ability at wolves in sight, read by the encounter reader as an attack on the group that names it
g, w, said = fresh("attack_ability_916a")
c = w.player_of(w.acting).character
volley = next(a for a in loadout.prepared(c) if a.id == "volley")
check("(the ranger brings Volley, a damaging fighting ability)", volley.effect.value == "damage" and volley.context.value == "combat",
      (volley.effect, volley.context))
sight(w, "wolf")
play(w, "I nock three arrows and loose them into the pack before they can rise.", kind="attack_the_group", ability="volley")
check("an attack that names a fighting ability, at a group in sight, starts the fight", w.combat is not None and not said, (said, w.combat))
check("...and that ability is the fight's first blow, made as the fight begins", first[:1] == ["volley"], first)
check("...the fight's own record has the first round's first act as the ranger's Volley, before either wolf's",
      w.combat is not None and opened(w) == (1, w.combat.fight.player.id, "volley"), opened(w))
g.close()

# ---- a fighting ability that is no blow is the opener too, as the ability path opens with it in sight
g, w, said = fresh("attack_ability_916b")
c = w.player_of(w.acting).character
step_ = next(a for a in loadout.prepared(c) if a.id == "hunter_s_step")
sight(w, "spider", n=1)
play(w, "I slip sideways on light feet and go for the spider.", kind="attack_the_group", ability=step_.id)
check("a fighting ability that strikes nothing (Hunter's Step) still opens the fight it is named with",
      w.combat is not None and first[:1] == [step_.id] and not said, (first, said))
g.close()

# ---- the hunt: a creature of this place named with an ability, none in view, is sought, and the fight opens with the ability
g, w, said = fresh("attack_ability_916c")
c = w.player_of(w.acting).character
wolf = w.world.bestiary["wolf"]
real_roll = encounters.roll
def found(*a, **k):
    f = combat.fighter_from_creature(wolf, 2, "normal", "e1", "wolf")
    f.hp = f.max_hp = 10**6
    return wolf, [f]
encounters.roll = found
w.combat, w.wildlife = None, None
first.clear()
w.on_attack(A(kind="attack", target="wolf", ability="piercing_shot"), "I go after a wolf and open with a piercing shot.")
encounters.roll = real_roll
check("an attack naming an ability at a creature of this place, none in view, goes looking and the fight begins",
      w.combat is not None and not said, (said, w.combat))
check("...with that ability as the first blow", first[:1] == ["piercing_shot"], first)
g.close()

# ---- a buff named with an attack goes up as the fight begins; no blow is made for it
g, w, said = fresh("attack_ability_916d")
c = w.player_of(w.acting).character
calm = Ability(id="t916_calm", name="Hunter's Calm", description="x", effect="buff", tier="light", reach="self", resource="stamina",
               context="combat", cost=0, cooldown=0, buff="precision")
c.actives.append(calm)
loadout.prepared(c)
if calm.id not in c.prepared:
    c.prepared.append(calm.id)
w.store.save_player(w.player_of(w.acting))
sight(w, "wolf")
play(w, "I settle my breathing and shoot at the wolves.", kind="attack_the_group", ability=calm.id)
check("a buff named with an attack: the fight begins", w.combat is not None and not said, (said, w.combat))
check("...the buff went up before the first blow", w.combat is not None and calm.id in w.combat.fight.player.buffs,
      w.combat and w.combat.fight.player.buffs)
check("...and no blow was made for it: the player's next line is the first", not any(first), first)
g.close()

# ---- in the book but not brought: refused as the ability path refuses it, and no fight begins
g, w, said = fresh("attack_ability_916e")
c = w.player_of(w.acting).character
loadout.prepared(c)
c.prepared.remove("volley")
check("(Volley is now in the book, not brought)", any(a.id == "volley" for a in loadout.book(c)))
w.store.save_player(w.player_of(w.acting))
sight(w, "wolf")
before = state(w)
play(w, "I loose a volley into the wolves.", kind="attack_the_group", ability="volley")
check("an attack naming an ability left in the book is refused with the ability path's words",
      any(s.startswith("Volley is in your book, but you did not bring it.") for s in said), said)
check("...and no fight begins: the wolves are still in sight", w.combat is None and w.wildlife is not None, (w.combat, w.wildlife))
check("...and the refusal is clean: no time passed, and health, stamina and mana are as they were", state(w) == before, (before, state(w)))
book_said = list(said)

w.forget_quarry(w.acting)                                # nothing in sight now, no fight, no one here, and the line names no creature
w.combat, w.present = None, []
said.clear(); notes.clear()
w.on_attack(A(kind="attack", ability="volley"), "I loose a volley into the dark.")
check("with nothing to fight, the attack says so as it always has, and the ability left in the book is not what it answers",
      "There's nothing here to fight." in notes and not said and w.combat is None, (notes, said))

sought = []
real_roll = encounters.roll
encounters.roll = lambda *a, **k: sought.append(k.get("seek", "")) or found()
said.clear(); notes.clear()
before = state(w)
w.on_attack(A(kind="attack", target="wolf", ability="volley"), "I go after a wolf and loose a volley.")
encounters.roll = real_roll
check("a creature of this place named with an ability left in the book: refused before the hunt, which never starts",
      any(s.startswith("Volley is in your book") for s in said) and not sought and w.combat is None
      and not any("You go looking" in n for n in notes), (said, sought, notes))
check("...and no time is spent looking: the clock and the pools are as they were", state(w) == before, (before, state(w)))
g.close()

# ---- a word that is no ability of theirs at all ("bow"): the attack is what was asked, and goes ahead with no opener
g, w, said = fresh("attack_ability_916f")
sight(w, "wolf")
play(w, "I draw my bow and shoot the wolves.", kind="attack_the_group", ability="bow")
check("an attack whose reading names an ability the character does not have goes ahead: the fight begins, unrefused",
      w.combat is not None and not said, (said, w.combat))
check("...with no blow made for the word", not any(first), first)
g.close()

# ---- the owner's ruling (2026-12-15, "plain attack"): a reading that names an ability the character does not have is a plain attack,
# even when the line's words hold the name of one left in the book; only an ability the reading itself names is refused
for reading, words in (("bow", "I draw my bow and loose a volley at the wolves."),
                       ("thunder_lance", "I hurl a thunder lance, then loose a volley at the wolves.")):
    g, w, said = fresh(f"attack_ability_916_plain_{reading}")
    c = w.player_of(w.acting).character
    loadout.prepared(c)
    c.prepared.remove("volley")
    w.store.save_player(w.player_of(w.acting))
    sight(w, "wolf")
    play(w, words, kind="attack_the_group", ability=reading)
    check(f"a reading naming '{reading}', which the ranger does not have, is a plain attack though the words name Volley, left in the "
          "book: the fight begins, unrefused, with no blow made for either", w.combat is not None and not said and not any(first),
          (said, w.combat, first))
    g.close()

# ---- an ability that is no fighting one is left unused: the attack goes ahead as asked
g, w, said = fresh("attack_ability_916g")
c = w.player_of(w.acting).character
mend = Ability(id="t916_mend", name="Fletcher's Hand", description="x", effect="crafting", tier="light", reach="self",
               resource="stamina", context="out_of_combat", cost=0, cooldown=0)
c.actives.append(mend)
loadout.prepared(c)
if mend.id not in c.prepared:
    c.prepared.append(mend.id)
w.store.save_player(w.player_of(w.acting))
sight(w, "wolf")
play(w, "I attack the wolves.", kind="attack_the_group", ability=mend.id)
check("an attack naming an ability that is no fighting one goes ahead as asked, with no blow made for it",
      w.combat is not None and not any(first) and not said, (w.combat, first, said))
g.close()

# ---- an ability used in and out of a fight (a field use given to it, engine/field.py) opens the fight only when it strikes
both = {"damage": Ability(id="t916_ember", name="Ember Dart", description="x", effect="damage", tier="light", reach="ranged",
                          resource="mana", context="both", cost=0, cooldown=0),
        "healing": Ability(id="t916_salve", name="Quick Salve", description="x", effect="healing", tier="light", reach="self",
                           resource="mana", context="both", cost=0, cooldown=0)}
for effect, ab in both.items():
    g, w, said = fresh(f"attack_ability_916_{effect}")
    c = w.player_of(w.acting).character
    c.actives.append(ab)
    loadout.prepared(c)
    if ab.id not in c.prepared:
        c.prepared.append(ab.id)
    check(f"({ab.name}, used in and out of a fight, is brought)", ab.id in {a.id for a in loadout.prepared(c)}, c.prepared)
    w.store.save_player(w.player_of(w.acting))
    sight(w, "wolf")
    play(w, f"I use {ab.name} and go for the wolves.", kind="attack_the_group", ability=ab.id)
    if effect == "damage":
        check("one that strikes opens the fight with it", w.combat is not None and first[:1] == [ab.id] and not said, (first, said))
    else:
        check("one that heals does not: the attack goes ahead, the fight begins with no blow made for it",
              w.combat is not None and not any(first) and not said, (w.combat, first, said))
    g.close()

# ---- the ability path keeps its refusals: the same words, from the same helper
g, w, said = fresh("attack_ability_916h")
c = w.player_of(w.acting).character
loadout.prepared(c)
c.prepared.remove("volley")
w.on_ability(A(kind="ability", ability="volley"), "I loose a volley.")
w.on_ability(A(kind="ability", ability="thunder_lance"), "I call a thunder lance.")
check("the ability path still refuses an ability left in the book (in the attack's words) and one not known (in its own)",
      said[:1] == book_said[:1] and said[1:2] == ["You don't have an ability called 'thunder_lance'."], (said, book_said))
g.close()

# ---- a second character (doc 45 rule 8): the lookup and the readied buff are the character's whose id is handed in
g, w, said = fresh("attack_ability_916i")
own = w.player_of(w.acting)
loadout.prepared(own.character)
sight(w, "wolf", n=1)
lead_before = dict(own.hunt or {})
two = simlib.stood_beside(w, "vessa")
two.character.prepared = [i for i in two.character.prepared if i != "volley"]           # hers is left in the book; the scene's is brought
two.hunt = {"stage": "sight", "place": two.location, "minutes": w.minutes, "creature": "wolf", "foes": []}
asked = A(kind="attack", ability="volley")
mine, theirs = w.brought_ability(w.acting, asked, "a volley"), w.brought_ability("vessa", asked, "a volley")
check("the lookup reads the abilities of the character whose id it is given",
      mine[0] is not None and mine[0].id == "volley" and theirs[0] is None and theirs[1] is not None
      and theirs[2].startswith("Volley is in your book"), (mine, theirs))
calm = Ability(id="t916_calm2", name="Hunter's Calm", description="x", effect="buff", tier="light", reach="self", resource="stamina",
               context="combat", cost=0, cooldown=0, buff="precision")
w.ready_buff("vessa", calm)
check("...and a buff readied for her is on her sighting, and the scene's own is as it was",
      two.hunt.get("buffs") == [calm.id] and (own.hunt or {}).get("buffs") == lead_before.get("buffs"), (two.hunt, own.hunt))
del w.player_of
g.close()

# ---- the attack run for her: the scene's acting id is hers, and the scene's own character stands beside her
g, w, said = fresh("attack_ability_916j")
own = w.player_of(w.acting)
loadout.prepared(own.character)
two = simlib.stood_beside(w, "vessa")                       # hers brings Volley
own.character.prepared = [i for i in own.character.prepared if i != "volley"]          # the scene's own left it in the book
own_kept = (list(own.character.prepared), own.hunt, list(own.character.book_seen))
cr = w.world.bestiary["wolf"]
foe = combat.fighter_from_creature(cr, 1, "normal", "e1", cr.name, "far")
foe.hp = foe.max_hp = 10**6
with (patch.object(type(w), "acting", new_callable=PropertyMock, return_value="vessa"),
      patch.object(type(w), "end_company", lambda self, who: None),              # (f1092) and this one, both
      patch.object(type(w), "mentor_round", lambda self, scene: None)):          # (f1056) ask for the first character's record, which this stand-in scene lacks
    w.keep_quarry("vessa", "sight", cr, [foe])
    first.clear()
    her_pools = state(w)[1:]
    w.on_attack(A(kind="attack", ability="volley"), "I loose a volley into the wolves.")
    her_pools_after = state(w)[1:]
check("run for her: her Volley, which she brought, is the first blow handed to the fight (the scene's own left it in the book)",
      not said and first[:1] == ["volley"], (said, first))
check("...the fight began from her sighting, and the scene's own character is as it was where this code reaches: its loadout and sighting",
      w.combat is not None and two.hunt is None and own_kept == (list(own.character.prepared), own.hunt, list(own.character.book_seen)),
      (two.hunt, own_kept, own.hunt))
fighter_moves = [m.id for m in w.combat.fight.player.moves] if w.combat is not None else []
check("...KNOWN, owed to the fight for several characters (docs/design/45 7.4): the fight is built for the scene's own record "
      "(FightService.characters), so her Volley, not among its fighter's moves, falls back to that fighter's weapon, and the round's "
      "costs and wounds are that record's, never hers",
      w.combat is not None and "volley" not in fighter_moves and opened(w)[1:2] == (w.combat.fight.player.id,) and opened(w)[2] != "volley"
      and her_pools_after == her_pools, (fighter_moves, opened(w), her_pools, her_pools_after))
del w.player_of
g.close()

CombatScene.turn = real_turn
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
