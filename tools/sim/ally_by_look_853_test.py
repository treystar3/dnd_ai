"""(f853) An ally is ordered, and handed things, by whatever the character knows them as (doc 48 row M4, machinery 4). An order
found an ally by full name and first name only, and a handed draught by a first name anywhere in the line: an ally the character
was never given the name of could not be told anything or handed anything, and the lines printed named them by a name the character
did not have. The class is every ally known only by look; the case here is a townsperson who fights beside the character and was
never named (a party member carrying "npc", as events.recruit_allies builds one), with an epithet and a trade. Held here:
- the unnamed townsperson ordered by "the <trade>", by the epithet with "the", with "an" and with no article, called at the head and
  at the end of the line, the order landing on them, first on the fight's first turn;
- handed a healing draught the same ways: it leaves the pack, heals them, counts as the turn's one item and costs no round;
- the acknowledgement, a refusal, "will have to wait", "You give ..." and the pane's row hold the look and never the name;
- two unnamed allies of one trade: the trade finds neither (a form two allies share is no one's), and nobody is ordered;
- a named hire is read and printed as before;
- once the character is given the name mid-fight, the name is printed at the next order;
- a fight with no such ally writes no map in its row; a row with the map survives resume; an old row carrying mentor_known loads
  into the map and her floor's line still names her as that character knows her;
- doc 45 rule 8: a second character who was never given the name orders by the look and reads the look; the first, who was given
  it, orders by name and reads the name; the map holds each by fighter; the first's regard, pack and order state are untouched by
  the second's turn but for what the order does to the fight; a draught the second hands over comes from the scene's own
  character's pack, as before this feature (pinned: the pack is left for the one player, docs/design/45).
Run: python tools/sim/ally_by_look_853_test.py"""
import json
import random
import re
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "tools")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc
uc.put("status_block", lambda *a, **k: None)
uc.put("combat_state", lambda *a, **k: False)
uc.put("combat_panel", lambda lines: PANE.append(list(lines)))
PANE = []


def read(u, k):
    """The fight's reader, stood in for: a draught in the line goes to the ally whose row in the request has the most of its words."""
    line = set(re.findall(r"[a-z]+", u.split('PLAYER TYPED: "')[1].split('"')[0].lower())) - {"a", "an", "the"}
    if "draught" not in line:
        return {"kind": "defend"}
    rows = re.findall(r"^  (\S+): (.+)$", u.split("ALLIES:\n")[1].split("\n\n")[0], re.M)
    shared = {i: len(line & set(re.findall(r"[a-z]+", words.lower()))) for i, words in rows}
    return {"kind": "item", "item": "healing draught", "buff_for": max(shared, key=shared.get) if any(shared.values()) else ""}


stub.a_CombatIntent = read
from engine import combat, damage, inventory, mentor, regard
from npc.models import NPC
from scenes.combat_scene import CombatScene
from services.fight import FightService

import io
sys.stdout = io.StringIO()                                # the round's summary, printed as plain text under the stand-in
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


def said(kind="narrate"):
    return [t for k, t in SHOWN if k == kind]


g = simlib.campaign("ally_by_look_853", "warrior", seed=5, minutes=600)
w = g.scene
w.narrate = lambda e, t="": None
w.player.character.id = "tamsin853"                       # the character's id is not the fighter's ("player")
ME = w.acting
here = w.player.location
oda = NPC(id="mill853", name="Oda Brennan", people="human", role="miller", location=here, epithet="an aproned woman", tier="known")
smiths = [NPC(id=f"smith853{x}", name=n, people="human", role="blacksmith", location=here, tier="known")
          for x, n in (("a", "Hale Morrow"), ("b", "Jory Fenn"))]
for n in [oda, *smiths]:
    w.store.save_npc(n)


def member(n, role="fighter"):
    return {"id": f"npc_{n.id}", "name": n.name, "role": role, "level": 3, "blurb": f"{n.name}, {n.role}", "npc": n.id, "event": "t853"}


w.player.party = [member(oda), {"id": "h853", "name": "Bram Voss", "role": "fighter", "level": 3}, *[member(s) for s in smiths]]
w.player.character.inventory.append(inventory.make_good("healing_draught", 8))
g.store.save_player(w.player)
wolf = w.world.bestiary["wolf"]
foes = [combat.fighter_from_creature(wolf, 2, "normal", f"e{i}", f"wolf {i}", "near") for i in (1, 2)]
for e in foes:
    e.max_hp = e.hp = 10 ** 5
w.combat = CombatScene.begin(w, wolf, foes, "It is on you:")
f = w.combat.fight
ODA, BRAM = "ally_npc_mill853", "ally_h853"
ally = f.get(ODA)
bram = f.get(BRAM)
check("(the townsperson and the hire fight beside the character)", ally is not None and bram is not None and ally.name == "Oda Brennan")
LOOK = "an aproned woman"
known = getattr(f, "known_as", None)
check("the fight's map, written at its start: what the character's fighter knows each ally with a person behind them as",
      isinstance(known, dict) and (known.get("player") or {}).get(ODA) == LOOK and BRAM not in (known.get("player") or {}), known)


def ordered(line, who="", target="e2", kind="focus", a=None):
    """The line typed as the character's turn: (the order landed on the ally with this target, the lines it printed)."""
    a = a or ally
    a.order, a.order_target = "", ""
    n, r0 = len(SHOWN), f.round
    w.combat.turn(line, who=who) if who else w.combat.turn(line)
    lines = [t for _k, t in SHOWN[n:]]
    return a.order == kind and (a.order_target == target or kind != "focus") and f.round == r0, lines


# ---- 1. orders by what the character knows them as, the first on the fight's first turn
first_round = f.round
for line, target in (("The miller, attack wolf 2", "e2"), ("The aproned woman, attack wolf 1", "e1"), ("An aproned woman, attack wolf 2", "e2"),
                     ("Aproned woman, attack wolf 1", "e1"), ("Attack wolf 2, aproned woman!", "e2"), ("Take wolf 1, the miller.", "e1")):
    ok, lines = ordered(line, target=target)
    text = " ".join(lines)
    check(f"{line!r}: the order lands on the townsperson, at no round", ok and f.round == first_round, (ally.order, ally.order_target, f.round, lines))
    check(f"...and the acknowledgement names them as the character knows them, never by the name", "an aproned woman to attack" in text
          and "Oda" not in text, lines)

# ---- 2. a refusal and the one-order-a-turn line hold the look
ok, lines = ordered("The miller, heal me", kind="heal")
check("a refusal of give_order names them by look, at the head of its line", any(t.startswith("An aproned woman has no healing to give") for t in lines)
      and not any("Oda" in t for t in lines), lines)
f.round += 1
n = len(SHOWN)
w.combat.turn("Bram, hold back. The miller, attack wolf 1.")
lines = [t for _k, t in SHOWN[n:]]
check("a named hire is ordered by name and the line says so", bram.order == "hold" and any("You tell Bram to hold back." in t for t in lines), lines)
check("...and the one waiting is named by look", any("An aproned woman will have to wait" in t or "an aproned woman will have to wait" in t for t in lines)
      and not any("Oda" in t for t in lines), lines)

# ---- 3. handed a draught the same ways
pack = w.player.character.inventory


def handed(line):
    """The line typed: (what it did, the lines printed)."""
    p = f.player
    f.item_round = 0
    p.counters.pop("items_used", None)
    p.counters.pop("items_round", None)
    ally.hp = ally.max_hp * 0.3
    hp0, n, r0 = ally.hp, len(SHOWN), f.round
    count0 = inventory.count_of(pack, good="healing_draught")
    w.combat.turn(line)
    lines = [t for _k, t in SHOWN[n:]]
    return (inventory.count_of(pack, good="healing_draught") == count0 - 1 and ally.hp > hp0 and f.round == r0
            and p.counters.get("items_used") == 1 and f.item_round == f.round), lines


for line in ("Give the miller a healing draught", "Give the aproned woman a draught", "I hand an aproned woman a healing draught",
             "Aproned woman, drink this draught", "Drink this draught, aproned woman"):
    ok, lines = handed(line)
    check(f"{line!r}: the draught leaves the pack, heals her, is the turn's one item, costs no round", ok, (ally.hp, lines))
    check("...and the line says whom by look, never the name", any(t.startswith(f"You give {LOOK} ") for t in lines) and not any("Oda" in t for t in lines), lines)

# ---- 4. the pane's row, built for the character it is shown to
PANE.clear()
w.combat.show()
rows = [r for p in PANE for r in p if r.startswith("ally ")]
row = next((a for a in w.combat.pane_data()["allies"] if a["id"] == ODA), {})
check("the pane's row of the ally is what the character knows them as", any(r.startswith("ally An aproned woman ") for r in rows)
      and not any("Oda" in r for r in rows) and row.get("name") == "An aproned woman", (rows, row.get("name")))

# ---- 5. two unnamed allies of one trade: the words find neither, and nobody is ordered
s1, s2 = f.get("ally_npc_smith853a"), f.get("ally_npc_smith853b")
for s in (s1, s2):
    s.order = ""
got = w.combat.orders_in("The blacksmith, attack wolf 1", who=ME)
check("'The blacksmith, attack wolf 1' with two blacksmiths: the trade is no one's, so no order is read",
      got == [] and not s1.order and not s2.order, [([a.id for a in t], k, x) for t, k, x in got])
s1.hp, s2.hp = s1.max_hp // 2, s2.max_hp // 2               # (f1132) a draught that only heals is given to somebody hurt
ok, lines = handed("Give the blacksmith a draught")
check("...and a draught for the blacksmith goes to one of them, never down the character's own throat", any(t.startswith("You give the blacksmith ") for t in lines), lines)
check("...while one of them is still found by the name typed", [a.id for a in (w.combat.orders_in("Hale, attack wolf 1", who=ME) or [([],)])[0][0]] == [s1.id])

# ---- 6. given the name mid-fight: the name from the next order
rec = w.store.load_npc(oda.id)
regard.own(rec, ME).name_known = True
w.store.save_npc(rec)
f.round += 1
ok, lines = ordered("Oda, attack wolf 1", target="e1")
check("once the character has her name, the order by name prints the name", ok and any("You tell Oda to attack" in t for t in lines), lines)
check("...the map has her name for that character", f.known_as.get("player", {}).get(ODA) == "Oda Brennan", f.known_as)
ok, lines = ordered("The miller, attack wolf 2", target="e2")
check("...and the trade still finds her, the line now naming her", ok and any("Instead, you tell Oda to attack" in t for t in lines), lines)

# ---- 6b. the regard changes before a save: the row written holds the map as derived, a resume agrees with it, and the watch is quiet
for knows, want in ((False, LOOK), (True, "Oda Brennan")):
    rec = w.store.load_npc(oda.id)
    regard.own(rec, ME).name_known = knows
    w.store.save_npc(rec)
    w.save_fight()
    w.combat = CombatScene.resume(w, w.store.load_combat())
    f = w.combat.fight
    ally, bram = f.get(ODA), f.get(BRAM)
    check(f"(name known: {knows}) saved and resumed: the map as it stands, and the fight in step with its row (f760's watch)",
          f.known_as.get("player", {}).get(ODA) == want and w.fight_out_of_step() == [], (f.known_as, w.fight_out_of_step()))
foes = f.enemies()

# ---- 7. the saved row
row_text = w.combat.to_json()
back, _c, why = FightService.resume(row_text)
check("a row with the map survives resume", back is not None and back.known_as == f.known_as, (why, back and back.known_as))
stale = json.loads(row_text)
stale["fight"]["known_as"] = {"player": {ODA: LOOK}}
sc = CombatScene.resume(w, json.dumps(stale))
check("...and the scene's resume writes it again as it stands now", sc is not None and sc.fight.known_as.get("player", {}).get(ODA) == "Oda Brennan",
      sc and sc.fight.known_as)
plain = combat.Combat(fighters=[combat.fighter_from_character(w.player.character), bram.model_copy(deep=True), foes[0].model_copy(deep=True)])
data = json.loads(FightService.row(plain, "wolf"))["fight"]
check("a fight with no ally with a person behind them writes no map in its row", "known_as" not in data and "mentor_known" not in data, sorted(data))
for label in (mentor.M["unnamed"], mentor.NAME):
    old = combat.Combat(fighters=[combat.fighter_from_character(w.player.character)], mentor=True)
    raw = json.loads(FightService.row(old, "wolf"))
    raw["fight"].pop("known_as", None)
    raw["fight"].update(mentor_known={"player": label}, mentor_in=True, mentor_line="Stay close.", mentor_saved=1)     # (f1059) all an older fight kept of hers
    back, _c, why = FightService.resume(json.dumps(raw))
    check(f"an old row carrying mentor_known ({label}) loads into the map", back is not None and back.known_as == {"player": {combat.MENTOR: label}},
          (why, back and back.known_as))
    check("...and her floor's line still names her as that character knows her", back is not None
          and damage.holder_name(back, back.player, back.floor_holder) == label)

# ---- 8. doc 45 rule 8: a second character who was never given the name
second = simlib.stood_beside(w, "second")
second.character.name = "Oswin Hale"
second.character.inventory = [inventory.make_good("healing_draught", 2)]
two = combat.fighter_from_character(second.character, "second")
combat.enters(f, two)
if "second" not in f.players:
    f.players.append("second")
import scenes.combat_scene as cs
real_service_of = cs.service_of


def two_cast(ws_, dice=None):
    """The fight's service told its cast of two, as a scene holding both will (first_notes_851_test does the same)."""
    s = real_service_of(ws_, dice)
    s.characters = [ws_.player.character, second.character]
    return s


cs.service_of = two_cast
check("rule 8: the cast holds the second's fighter under their id", w.combat.viewer("second") == "second" and w.combat.viewer() == "player")
try:
    w.combat.viewer("nobody853")
    refused = False
except LookupError:
    refused = True
check("rule 2: an id the fight's cast does not hold is refused, never shown the first character's knowing", refused)
f.round += 1
mine0 = rec.regard.get(ME).model_dump()
pack0 = inventory.count_of(pack, good="healing_draught")
bram_order = (bram.order, bram.order_target)
ok, lines = ordered("The miller, attack wolf 2", who="second", target="e2")
check("rule 8: the second orders her by the trade; the order lands", ok, (ally.order, ally.order_target, lines))
check("rule 8: ...and reads the look, never the name the first was given", any("an aproned woman to attack" in t for t in lines)
      and not any("Oda" in t for t in lines), lines)
check("rule 8: the map holds each character's fighter: the second by look, the first by name",
      f.known_as.get("second", {}).get(ODA) == LOOK and f.known_as.get("player", {}).get(ODA) == "Oda Brennan", f.known_as)
ok, lines = ordered("Oda, attack wolf 1", who="second", target="e1")
check("rule 8: a name the second was never given still finds her (nothing read today stops being read)", ok, lines)
check("rule 8: ...but the line does not print the name to the second", lines and not any("Oda" in t for t in lines), lines)
ok, lines = ordered("An aproned woman, attack wolf 2", who="second", target="e2")
check("rule 8: the second, by the epithet with 'an'", ok and not any("Oda" in t for t in lines), lines)
f.round += 1
ok, lines = ordered("Oda, attack wolf 1", target="e1")
check("rule 8: the first orders by name and reads the name", ok and any("You tell Oda to attack" in t for t in lines), lines)
check("rule 8: the first's regard, pack and other orders are untouched by the second's turns",
      w.store.load_npc(oda.id).regard.get(ME).model_dump() == mine0 and inventory.count_of(pack, good="healing_draught") == pack0
      and (bram.order, bram.order_target) == bram_order)
f.item_round = 0
f.player.counters.pop("items_used", None)
ally.hp = ally.max_hp * 0.3
n = len(SHOWN)
w.combat.turn("Give the miller a healing draught", who="second")
lines = [t for _k, t in SHOWN[n:]]
check("rule 8 (pinned): a draught the second hands over is named to them by look, and comes from the scene's own character's pack",
      any(t.startswith(f"You give {LOOK} ") for t in lines) and inventory.count_of(pack, good="healing_draught") == pack0 - 1
      and inventory.count_of(second.character.inventory, good="healing_draught") == 2, lines)
cs.service_of = real_service_of
del w.player_of

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
