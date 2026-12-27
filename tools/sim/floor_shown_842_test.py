"""(f842) The floor honest (doc 42 step 1h, row H1; docs/design/46 section C): a harm a floor holds shows what it took, and the
mentor's floor says who turned it. Every blind tester met it in the first wolf hunt: the mentor's floor held the player at 1, and the
fight's line, the pane's recap, the working on hover and the narrator's marker all said "11 damage", ten rounds running, with nothing
saying the blow was turned. The owner, 2026-11-25: "the health floor is so the tutorial isn't failable": every floor holds what it held
(no health, fall or die moves); only what is shown changes.
Held here, for every floor and not the mentor's alone: the mentor's floor holding a blow in part and whole, in the fight's line, the
recap, the hover's working, the narrator's event and marker, the turn's record, with the two lines the owner approved word for word;
Deathward (a floor with its own line) and Deathless (one with none) on a blow, and on a rebound, the figure true and their lines as they
were; a blow no floor holds, as before; the round's sum of damage on the held one; the hunt played through the scene, her name as the
character knows her; and rule 8 of doc 45, a second character hit and held, named with her as they know her.
Run: python tools/sim/floor_shown_842_test.py"""
import random
import re
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
from types import SimpleNamespace as NS
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
CHOICE = [{"kind": "defend"}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))
ASKED = []
stub.a_Narration = lambda u, k: (ASKED.append(u) or {"text": "The fight rages on."})
SHOWN = simlib.quiet_console()
import config
from engine import battlefield as bf
from engine import combat, facts, ground_words, mentor, streams, turnlog
from engine.names import cap_first
from scenes.combat_scene import place_figures

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


P = ground_words.flat(ground_words.P)
REST, ASIDE = P.get("floor_rest", ""), P.get("floor_aside", "")
check("the two approved lines are in data, word for word", REST == "{mentor} blocks the rest." and ASIDE == "{mentor} knocks the {attacker}'s {bite} aside.",
      (REST, ASIDE))
check("...checked at startup like the recap's other words", not ground_words.problems(), ground_words.problems())
check("...with no dash", "-" not in REST + ASIDE and "—" not in REST + ASIDE)


def fighter(fid, side, hp=10 ** 6, dmg=12, name=None, **kw):
    attrs = {a: 12 for a in combat.ATTRIBUTES}
    return combat.Fighter(id=fid, name=name or fid, side=side, level=5, attrs=attrs, hp=hp, max_hp=kw.pop("max_hp", hp),
                          stamina=10 ** 4, max_stamina=10 ** 4, mana=10 ** 4, max_mana=10 ** 4, weapon_damage=dmg,
                          weapon_attrs=["strength"], hold=2, **kw)


def fight(*fs, known=None, **kw):
    f = combat.Combat(fighters=list(fs), record=True, serial="fs", **kw)
    if known is not None and "known_as" in combat.Combat.model_fields:
        f.known_as = {fid: {combat.MENTOR: v} for fid, v in known.items()}
    combat.ensure_field(f)
    f.opened = True
    return f


def blow_of(f, att, dfn):
    """The last blow fact of att's on dfn, its record in the hits, and the floor's fact after it (or None)."""
    b = next((x for x in reversed(f.facts) if x.kind == "blow" and x.by == att.id and x.on == dfn.id), None)
    rec = next((h for h in f.hits if b is not None and h["id"] == b.ref), None)
    held = next((x for x in f.facts if b is not None and x.kind == "held" and x.on == dfn.id and x.n < b.n), None)
    return b, rec, held


def bite(hp, seeds=200, known=None, setup=None, weapon="bite", label="attacks (bite)", how="", dmg=40, mentor=True):
    """A wolf's bite on the player at this health, in a fight with the mentor's floor; the first seed it lands on."""
    for seed in range(seeds):
        p = fighter("player", "player", hp=hp, max_hp=100, name="Tamsin Reed")
        wolf = fighter("e1", "enemy", dmg=dmg, name="wolf 1", weapon_name=weapon)
        if setup:
            setup(p, wolf)
        f = fight(p, wolf, floor_holder=combat.MENTOR if mentor else "", known={"player": "Maren Holt"} if known is None else known)   # (f1056)
        bf.engage(f, wolf, p)
        combat.apply_damage(f, wolf, p, 1.0, label, random.Random(seed), how=how)
        b, rec, held = blow_of(f, wolf, p)
        if b is not None and b.result in ("hit", "crit", "graze"):
            return f, p, wolf, b, rec, held
    return None


streams.begin(8, 1, "I fight.")

# ---- 1. the mentor's floor, some of the blow lands: what landed, then who blocked the rest
got = bite(5)
check("(a seed where the bite lands on the player at 5 health)", got is not None)
if got:
    f, p, wolf, b, rec, held = got
    check("the floor holds exactly as before: the player stands at 1, the floor counted once", p.hp == 1 and f.mentor_saved == 1, (p.hp, f.mentor_saved))
    check("its fact names the mentor's floor and what it took", held is not None and held.what == "mentor_floor" and held.figures.get("hp") == -4,
          held)
    check("the blow's figure is what it took: 4", b.figures.get("damage") == 4, b.figures)
    check("the fight's line: the recap's own line for the blow with 4, then the approved sentence, her name as he knows her",
          re.fullmatch(r"wolf 1 attacks \(bite\) Tamsin Reed: 4 damage( \((graze|critical)\))?(, \d+ absorbed)?\. Maren Holt blocks the rest\.", b.line),
          b.line)
    recap = [r["line"] for r in facts.recap(f, f.round)]
    check("the recap shows that line, once, and no figure the blow did not take", recap.count(b.line) == 1
          and not any(re.search(r": (?!4 damage)\d+ damage", s) for s in recap), recap)
    check("the hover's working ends on 4 and its figure says 4", rec is not None and rec["final"] == 4 and re.fullmatch(r"\((graze, |critical, )?4 damage\)", rec["figure"]),
          rec and (rec["final"], rec["figure"]))
    ev = next((s for s in f.story if f"[{rec['tag']}]" in s), "") if rec else ""
    check("the narrator's event for the blow keeps the blow's force: its words are the dealt figure's, as they always were",
          ev and (combat.severity(rec.get("dealt", -1), 100) in ev or "glancing" in ev) and rec.get("dealt", 0) > 4, (ev, rec and rec.get("dealt")))
    check("...and the floor's own words to the narrator say whose hand it was", any("hand is there before the fall" in s for s in f.story), f.story)
    marked = place_figures(f"It bites. [{rec['tag']}]", f.hits, False) if rec else ""
    check("the narrator's marker for it shows 4", re.search(r"\((graze, |critical, )?4 damage\)", marked) and "11" not in marked, marked)

# ---- 2. the mentor's floor, nothing lands: her line stands in place of the blow's
got = bite(1)
check("(a seed where the bite lands on the player at 1 health)", got is not None)
if got:
    f, p, wolf, b, rec, held = got
    check("held at 1, as before", p.hp == 1 and f.mentor_saved == 1)
    check("the blow's figure is 0", b.figures.get("damage") == 0 and rec["final"] == 0, (b.figures, rec["final"]))
    check("the line is the approved one, word for word: Maren Holt knocks the wolf's bite aside.", b.line == "Maren Holt knocks the wolf's bite aside.", b.line)
    recap = [r["line"] for r in facts.recap(f, f.round)]
    check("the recap shows it and no damage at all for the blow", "Maren Holt knocks the wolf's bite aside." in recap
          and not any(re.search(r"[1-9]\d* damage", s) for s in recap), recap)
    check("the hover keeps the blow's working, on 0", facts.recap(f, f.round)[-1]["hit"] == rec["id"] and re.fullmatch(r"\((graze, |critical, )?0 damage\)", rec["figure"]),
          (facts.recap(f, f.round), rec["figure"]))
    marked = place_figures(f"It bites. [{rec['tag']}]", f.hits, False)
    check("the narrator's marker for it shows 0", re.search(r"\((graze, |critical, )?0 damage\)", marked), marked)

# a stranger to her: the name the game shows for her until she gives it
got = bite(1, known={"player": mentor.M["unnamed"]})
check("one who does not know her name reads what they can see of her", got is not None and got[3].line == f"{mentor.M['unnamed']} knocks the wolf's bite aside.",
      got and got[3].line)
# a blow told with no weapon of its own has no noun: its own line with what it took, and no sentence nobody approved
got = bite(1, how="with a howl that is all teeth")
check("a blow of its own phrase that landed none: its own line with 0, no sentence after it",
      got is not None and re.fullmatch(r"wolf 1 attacks \(bite\) Tamsin Reed: 0 damage( \((graze|critical)\))?(, \d+ absorbed)?", got[3].line), got and got[3].line)
got = bite(5, how="with a howl that is all teeth")
check("...and one that landed some: its own line, then floor_rest", got is not None and got[3].line.endswith(": 4 damage. Maren Holt blocks the rest.")
      or (got is not None and re.search(r": 4 damage.*\. Maren Holt blocks the rest\.$", got[3].line)), got and got[3].line)
# no entry for the struck fighter: no more than a hand (f1056: a holder may be anyone), never her name
got = bite(1, known={})
check("a fighter the fight has no entry for reads a hand, never her name", got is not None
      and got[3].line == f"{cap_first(ground_words.P['floor_unnamed'])} knocks the wolf's bite aside.", got and got[3].line)

# ---- 3. other floors: Deathward (its own line) and Deathless (none): the figure true, their lines as they were
for name, setup, after, line in (
        ("Deathward", lambda p, w: p.legendary.__setitem__("deathward", 10), lambda x: x.hp == 11, "Tamsin Reed should have fallen - Deathward holds them to life"),
        ("Deathless", lambda p, w: p.legendary.__setitem__("deathless", 1), lambda x: x.hp == 1, None)):
    got = bite(5, setup=setup, mentor=False)
    check(f"(a seed where the bite lands on a {name} player)", got is not None)
    if not got:
        continue
    f, p, wolf, b, rec, held = got
    took = max(0, round(5 - p.hp))
    check(f"{name} holds as before", after(p) and p.alive, p.hp)
    check(f"{name}: the blow's figure, its line and its working are what it took ({took})", b.figures.get("damage") == took and rec["final"] == took
          and re.search(rf": {took} damage", b.line) and "blocks the rest" not in b.line and "aside" not in b.line, (b.figures, b.line, rec["final"]))
    check(f"{name}: the floor's own line is as it was", (held is not None and held.line == line) if line else (held is not None and not held.line),
          held)

# a rebound: Retribution turns the force back on a Deathward wolf and a Deathless one; what it says it returned is what it took
for name, key, line in (("Deathward", "deathward", "wolf 1 should have fallen - Deathward holds them to life"), ("Deathless", "deathless", None)):
    found = None
    for seed in range(200):
        p = fighter("player", "player", name="Tamsin Reed")
        p.legendary["retribution"] = 100
        wolf = fighter("e1", "enemy", hp=5, max_hp=100, dmg=40, name="wolf 1")
        wolf.legendary[key] = 10 if key == "deathward" else 1
        f = fight(p, wolf)
        bf.engage(f, wolf, p)
        combat.apply_damage(f, wolf, p, 1.0, "attacks (bite)", random.Random(seed))
        said = [x for x in f.facts if "Retribution returns" in x.line]
        if said:
            found = (f, wolf, said[0])
            break
    check(f"(a seed where Retribution turns the bite back on a {name} wolf)", found is not None)
    if found:
        f, wolf, said = found
        took = max(0, round(5 - wolf.hp))
        held = next((x for x in f.facts if x.kind == "held" and x.on == wolf.id), None)
        check(f"a rebound on {name}: held as before, and the line says it returned what it took ({took})", held is not None
              and said.line == f"Retribution returns {took} damage to wolf 1", (said.line, wolf.hp))
        own = {x.line for x in f.facts if x.kind == "held" and x.on == wolf.id and x.line and "Retribution" not in x.line}
        check(f"a rebound on {name}: the floor's own line as it was", own == ({line} if line else set()), own)

# side harm: Thorns turn the bite back on a Deathless wolf; the words of the harm say what it took
found = None
for seed in range(200):
    p = fighter("player", "player", name="Tamsin Reed")
    p.legendary["thorns"] = 5000
    wolf = fighter("e1", "enemy", hp=5, max_hp=100, dmg=40, name="wolf 1")
    wolf.legendary["deathless"] = 1
    f = fight(p, wolf)
    bf.engage(f, wolf, p)
    combat.apply_damage(f, wolf, p, 1.0, "attacks (bite)", random.Random(seed))
    said = [s for s in f.log if "thorns:" in s]
    if said:
        found = (f, wolf, said[0])
        break
check("(a seed where the thorns answer the bite)", found is not None)
if found:
    f, wolf, said = found
    check("side harm a floor held: the thorns' line says what they took (4), the wolf held at 1",
          wolf.hp == 1 and said == "wolf 1 is hurt by Tamsin Reed's thorns: 4", (said, wolf.hp))

# ---- 4. a blow no floor holds: everything as before
got = bite(10 ** 5, mentor=False)
if got:
    f, p, wolf, b, rec, held = got
    took = round(10 ** 5 - p.hp)
    check("a blow no floor holds: its figure, line and working are what was dealt, no floor's fact, no new words",
          held is None and b.figures.get("damage") == took == rec["final"] and re.search(rf": {took} damage", b.line)
          and "Maren" not in b.line, (b.line, took, rec["final"]))
got = bite(10 ** 5)
check("...nor one the mentor's floor stands over and does not hold", got is not None and got[5] is None and "Maren" not in got[3].line, got and got[3].line)

# ---- 5. the hunt through the scene: the pane's recap, the hover, the narrator's request, the turn's record and the round's sum
from engine import damage, regard
from npc import authored
from scenes.combat_scene import CombatScene, service_of
from services.fight import RoundIntent


def hunt(name, as_head=False, rounds=3):
    """The first hunt, the wolves made strong and the player at 9, played `rounds` rounds of a guard. The character's id is not
    "player". as_head: every reader shows what was dealt, as HEAD did (the shown figure and the floor's line turned off)."""
    keep = damage.shown, damage.held_line
    if as_head:
        damage.shown = lambda combat_, since, f_, dealt: round(dealt)
        damage.held_line = lambda combat_, held, att, dfn, line, took, noun: line
    try:
        g = simlib.campaign(name, "warrior", seed=5, location="greywood", never_mentor=False)
        w = g.scene
        w.narrate = lambda e, t="": None
        w.show_exits = lambda *a, **k: None
        w.player.character.id = "vessa"
        g.store.save_player(w.player_of(w.acting))  # (c322) Rename the primary record before the fight reads both views.
        config.TURN_LOG_PATH = str(simlib.saves_path(f"{name}_turns.jsonl"))
        mentor.set_stage(w.player, "hunt")
        w.player.mentor["introduced"] = True
        her = authored.make(mentor.M["npc"], w.world)        # (f1056) her record, as a campaign's opening makes it, and her name given
        regard.own(her, w.acting).name_known = True
        g.store.save_npc(her)
        w.mentor_wolves()
        f = w.combat.fight
        for e in f.enemies():
            e.weapon_damage *= 20
        f.player.hp = 9
        asked, shown, made = [], [], []
        for r in range(rounds):
            n0, a0, s0 = f.fact_seq, len(ASKED), len(SHOWN)
            turnlog.begin()
            w.combat.turn("I set my guard")
            turnlog.end()
            asked.append(ASKED[a0:])
            shown.append([t for k, t in SHOWN[s0:] if k == "narrate"])
            made.append((facts.since(f, n0), [dict(h) for h in f.hits]))
            if not w.combat:
                break
        return w, f, asked, shown, made
    finally:
        damage.shown, damage.held_line = keep


config.TURN_LOG = True
turnlog.tap()
w0, f0, asked0, shown0, made0 = hunt("floor842_head", as_head=True)
w, f, asked, shown, made = hunt("floor842")
me = f.player
check("(the same hunt played twice, the floor holding in it)", f.mentor_saved > 0 and f.mentor_saved == f0.mentor_saved and len(asked) == len(asked0),
      (f.mentor_saved, f0.mentor_saved))
check("for every round, the narration request is byte for byte what HEAD builds (no model is asked anything new)",
      asked == asked0 and all(asked), [(len(a), len(b)) for a, b in zip(asked, asked0)])
lines, sums_ok, held_n, placed_ok = [], True, 0, []
for (new, hits), told_now in zip(made, shown):
    for x in new:
        if x.kind == "blow" and x.on == me.id and x.result in ("hit", "crit", "graze"):
            held = next((h for h in reversed(new) if h.kind == "held" and h.on == me.id and h.by == x.by and h.n < x.n), None)
            lost = -(held.figures.get("hp", 0) if held is not None else x.figures.get("hp", 0))
            if abs(x.figures.get("damage", 0) - lost) >= 0.5:
                sums_ok = False
                print("  sum off:", x, held, file=sys.__stdout__)
            if held is not None:
                held_n += 1
                lines.append(x.line)
                rec = next(h for h in hits if h["id"] == x.ref)
                placed_ok.append((rec["figure"], rec["final"] == round(lost) and any(rec["figure"] in t for t in told_now)))
check("(rounds where her floor held a bite)", held_n > 0, held_n)
check("each bite's figure is the health it took, so the round's sum is what the player lost", sums_ok)
check("the figure placed after the narration for each held bite is what it took", placed_ok and all(ok for _, ok in placed_ok), placed_ok)
label = w.mentor_label()
check("the character's id is not the fighter's: the fight maps them through its cast, and her name is the character's to know",
      w.player.character.id == "vessa" and me.id == "player" and f.known_as == {"player": {combat.MENTOR: label}} and label == mentor.NAME, (f.known_as, label))
check("each held bite's line has her name as the player knows her", lines and
      all(s.endswith(f"{label} blocks the rest.") or s.startswith(f"{label} knocks the ") for s in lines), (label, lines))
recap = [r["line"] for r in facts.recap(f)]
on_me = [int(m.group(1)) for s in recap for m in [re.search(rf"{re.escape(me.name)}: (\d+) damage", s)] if m]
check("the pane's recap holds no figure greater than what the player had to lose", all(n <= 8 for n in on_me), recap)
print("  the recap of the last round, as the pane shows it:", recap, file=sys.__stdout__)
rows = []
try:
    import json
    rows = [json.loads(s) for s in open(config.TURN_LOG_PATH, encoding="utf-8")]
except OSError:
    pass
told = " ".join(s["text"] for r in rows for s in r.get("shown", []))
figs = [int(x) for x in re.findall(r"\((?:graze, |critical, )?(\d+) damage\)", told)]
check("the turn's record shows the held bites' figures as taken: none above the 8 the player could lose", rows and figs and max(figs) <= 8, (figs, told[-600:]))

# every round's door (services/fight.py round): a resumed fight's round and one asked of the service rewrite her names too
if w.combat:
    w.combat = CombatScene.resume(w, w.combat.to_json())
    w.combat.fight.known_as = {}
    w.combat.turn("I set my guard")
    check("a fight resumed from its saved row: the round rewrites who she is to each one", w.combat is None or w.combat.fight.known_as == {"player": {combat.MENTOR: label}},
          w.combat and w.combat.fight.known_as)
if w.combat:
    ft = w.combat.fight
    ft.known_as = {}
    svc = service_of(w, random.Random(3))
    out = svc.round(ft, RoundIntent(kind="talk", target=ft.enemies()[0].id, words="easy now"))
    check("words at the foes in her fight are refused before any round (f847), so they pass no door",
          out.kind == "refused" and ft.known_as == {}, (out.kind, ft.known_as))
    svc.round(ft, RoundIntent(kind="defend", words="I set my guard"))
    check("a round asked of the service goes through the same door", ft.known_as == {"player": {combat.MENTOR: label}}, ft.known_as)

# ---- 6. rule 8: a second character beside the first is the one hit and held, named with her as they know her
second = simlib.stood_beside(w, "second", mentor={})
second.character.name = "Oswin Hale"
f2 = w.combat.fight if w.combat else None
check("(the hunt still going, for the second character)", f2 is not None)
if f2 is not None:
    two = combat.fighter_from_character(second.character, "second")
    two.hp, two.max_hp = 1, 100
    combat.enters(f2, two)
    if f2.players and "second" not in f2.players:
        f2.players.append("second")
    svc = service_of(w, random.Random(5))
    svc.characters = [w.player.character, second.character]
    svc.round(f2, RoundIntent(kind="defend", words="I set my guard"))
    known = f2.known_as
    check("rule 8: through the cast, the fight knows her as each character does: the second a stranger, the first by name",
          known.get("second", {}).get(combat.MENTOR) == mentor.M["npc"]["epithet"] and known.get("player", {}).get(combat.MENTOR) == mentor.NAME, known)
    wolf = next((e for e in f2.enemies() if e.alive), None)
    for hp, want in ((5, rf"{re.escape(wolf.name if wolf else '')} attacks \(bite\) Oswin Hale: 4 damage.*\. {re.escape(mentor.M['unnamed'])} blocks the rest\."),
                     (1, re.escape(f"{mentor.M['unnamed']} knocks the wolf's bite aside."))):
        got = None
        for seed in range(200):
            if wolf is None or not two.alive:
                break
            two.hp = hp
            k0 = f2.fact_seq
            bf.engage(f2, wolf, two)
            combat.apply_damage(f2, wolf, two, 1.0, f"attacks ({wolf.weapon_name})", random.Random(seed))
            b = next((x for x in facts.since(f2, k0) if x.kind == "blow" and x.on == "second" and x.result in ("hit", "crit", "graze")), None)
            if b is not None and two.hp == 1:
                got = b
                break
        check(f"rule 8 (at {hp} health): the second, held, is named and reads her as they know her, a stranger", got is not None and two.alive
              and re.fullmatch(want, got.line), got and got.line)
    check("rule 8: ...and the first character's record is as it was", w.player.mentor.get("introduced") is True and w.player.character.name != "Oswin Hale")
    del w.player_of

if bad:
    print(f"\n{len(bad)} FAILED", file=sys.__stdout__)
    sys.exit(1)
print("\nall passed", file=sys.__stdout__)
