"""(f890) A use or heal that would change nothing is refused, nothing spent (docs/design/77_engine_fault_fixes.md, fault 6; the owner's
Q24 and Q29; found by c248: "Drink the green one." and "Use the bandage on myself" at 116 of 116 health used them up). Full is what the
player sees (the vitals show the whole number), engine/pools.py `full`; a thing from the acting character's pack that would raise no
pool shown below full, ease no hunger and give no new gift is refused with use_does_nothing and kept; a thing with no use the game
knows (the torch) with use_kept; a healing ability or a field treatment outside a fight that would mend nothing for the one who uses it
is refused with heal_does_nothing before its cost, its clock and its cooldown; a hire's tending that would give back no whole point is
nothing to tend. A refusal leaves the line's later steps to run. Held here, through the real handlers, the class away from the found
case first:
- pools: full on the shown number, restores_of, would_restore; told_restored on the shown values;
- a use from the pack: a mana tonic at full refused and kept (the outcome says not consumed) and at half used; 115.6 of 116 is full; a
  thing eaten never refused (the owner's Q34): a trail ration with full pools and no hunger eaten and told it changes nothing; a
  Symbiosis meal gives its gift only when new, and the same gift held is eaten without it; a torch refused with use_kept, hurt or not; a returned item from a compound line kept;
  #useitem at full; a refused use leaves the move after it to run; a second character at full refused while the first is hurt, and
  the other way round (checklist 8);
- a healing ability at full refused with no cost, no clock and no cooldown, also with too little mana (never "too drained"), and used
  when hurt; a heal on a fallen creature unchanged;
- a field treatment: at full health and stamina refused before any time passes, the line's later step still run; paid in mana, done
  when only tired, its words the measured change; paid in stamina, refused at full health though tired; a fallen companion still
  raised at full health; on a fallen creature unchanged; done when hurt, told what it mended, the player's note as before;
- a hire's tending that would give back no whole point: nothing to tend, no time, no "+0 health", no "feel better"; one that would, as
  before;
- told.yaml's three kinds, the owner's words, every line drawn and filled; data_check: a food declares what it restores;
- last, the found case: a healing draught and a bandage at full health.
Run: python tools/sim/use_nothing_890_test.py"""
import re
import sys
from unittest.mock import patch
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 9)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the stub hands over: what the engine does with it is the point
from core.models import Ability, Companion, Passive, PowerTier
from engine import data_check, inventory as inv, ledger, needs, pools, techniques, told, world_perks
from llm.contracts import ActionIntent
from scenes import inventory_actions
from ui import console as uc

needs.N.update(hunger_per_hour=0, fatigue_per_hour=0, fight={"hunger": 0, "fatigue": 0})     # the meters hold still: each case sets them
for _name in ("show_inventory", "status_block"):               # the pack's Use button redraws both: not read here
    uc.put(_name, lambda *a, **k: None)

bad = []
def used_line(words: str) -> str:
    """The narrator's fact for a use: the good's name, what it is, then `words`' measured change."""
    good, change = words.split(": ", 1)
    return f"The player uses {good} ({inv.GOODS[inv.is_good(good)].description}): {change}"


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def tried(f, *a, **k):
    """f(*a, **k), or the fault as text: what is not built yet fails its check, never the run."""
    try:
        return f(*a, **k)
    except Exception as e:                            # noqa: BLE001
        return f"{type(e).__name__}: {e}"


g = simlib.campaign("use_nothing_890", seed=9, location="tilted_plough")
ws, store = g.scene, g.store
ws.enter("tilted_plough")
ws.wildlife = None
ws.maybe_encounter = lambda *a, **k: False                 # no meeting: what the line does is the point
me = lambda: ws.player_of(ws.acting).character
c = me()
H, S, M = (pools.maximum(c, p) for p in ("health", "stamina", "mana"))

# ---- the owner's lines (Q29, revised after the blind reads and the owner's "Swap the three"), word for word, each drawn and filled
OWNER = {
    "use_does_nothing": ["You don't need the {thing} yet.", "The {thing} can wait.", "You keep the {thing}."],
    "use_kept": ["You keep the {thing} for later.", "The {thing} stays in your pack for now.", "You leave the {thing} in your pack."],
    "heal_does_nothing": ["You're whole. {ability} has nothing to mend.", "You're unhurt. {ability} can wait.", "Nothing for {ability} to tend."],
}
for kind, lines in OWNER.items():
    check(f"told.yaml {kind}: the owner's three lines, word for word", told.T.get(kind) == lines, told.T.get(kind))
    facts = {"thing": "mana tonic"} if "{thing}" in lines[0] else {"ability": "Mend"}
    drawn = [tried(told.say, kind, n, **facts) for n in range(3)]
    check(f"...each of {kind}'s lines drawn in turn and filled, nothing left unfilled, no dash",
          drawn == [l.format(**facts) for l in lines] and not any("{" in d or chr(0x2014) in d or chr(0x2013) in d for d in drawn), drawn)
check("told.problems() finds nothing in the new kinds", not [p for p in told.problems() if any(k in p for k in OWNER)], told.problems())


def lines_of(kind: str, **facts) -> set:
    """Every line of a kind as the player reads it: the one drawn must be one of these."""
    return {tried(told.say, kind, n, **facts) for n in range(len(told.T.get(kind) or []))} if kind in told.T else set()


# ---- pools: full on the shown number, restores_of, would_restore
FULL, RO, WR = (getattr(pools, n, None) for n in ("full", "restores_of", "would_restore"))
full = lambda *a: tried(FULL, *a) if FULL else "full is not built"
check("full: 115.6 of 116 shows full; a value handed in is read in its place", full(c, "health", H - 0.4) is True
      and full(c, "health", H - 0.6) is False and full(c, "health", H) is True, (H, full(c, "health", H - 0.4), full(c, "health", H - 0.6)))
c.health = H - 0.4
check("...and the character's own value read when none is handed in", full(c, "health") is True, full(c, "health"))
c.health = H - 1
check("...one shown point short is not full", full(c, "health") is False, full(c, "health"))
c.health = float(H)
G = inv.GOODS
check("restores_of: the good's own restores, the one source, and no default for a food", RO is not None
      and tried(RO, G["venison"]) == G["venison"].restores and tried(RO, G["torch"]) == {}
      and tried(RO, G["venison"].model_copy(update={"restores": {}})) == {}, tried(RO, G["torch"]) if RO else "restores_of is not built")


def wr(good, gift=False, **fracs):
    c = me()
    set_pools(c, **{"health": 1.0, "stamina": 1.0, "mana": 1.0, "hunger": 0.0, **fracs})
    return tried(WR, c, G[good], gift) if WR else "would_restore is not built"


def set_pools(c, **fracs):
    for pool, f in fracs.items():
        if pool == "hunger":
            c.hunger = float(f)
        else:
            setattr(c, pool, pools.maximum(c, pool) * f)


check("would_restore: a draught at full does nothing, hurt it does", wr("healing_draught") is False and wr("healing_draught", health=0.5) is True)
check("...a ration: nothing with full pools and no hunger, something when tired",
      wr("trail_ration") is False and wr("trail_ration", stamina=0.5) is True)
with patch("engine.needs.on", return_value=True):
    hungry_on = wr("trail_ration", hunger=40)
check("...hunger counts only while needs are on (needs.yaml): hungry with needs on is something, with needs off (as shipped) nothing",
      hungry_on is True and (wr("trail_ration", hunger=40) is False if not needs.on() else True), (hungry_on, needs.on()))
check("...a new gift is a change, whatever the pools", wr("hearty_meal", True) is True and wr("hearty_meal") is False)
check("...a mana tonic reads only mana: hurt elsewhere, full of mana, it does nothing", wr("mana_tonic", health=0.3, stamina=0.3) is False)

# ---- told_restored on the shown values
TR = pools.told_restored
ch = lambda b, a: {"before": b, "after": a}
check("told_restored: a pool that showed full before and after says already full, never restored (115.6 to 116)",
      TR(c, {"health": ch(H - 0.4, H)}) == "it changes nothing (health already full)", TR(c, {"health": ch(H - 0.4, H)}))
check("...a pool raised to show full is restored to full though its stored value is short of the top",
      TR(c, {"health": ch(H - 5, H - 0.4)}) == "health restored to full", TR(c, {"health": ch(H - 5, H - 0.4)}))
half = H // 2
check("...a rise too small to move the shown number is no rise", TR(c, {"health": ch(half + 0.1, half + 0.3)}) == "it changes nothing",
      TR(c, {"health": ch(half + 0.1, half + 0.3)}))
check("...f889's words hold elsewhere", TR(c, {"health": ch(H / 2, H * 0.8)}) == "some health restored"
      and TR(c, {"mana": ch(M / 2, M)}) == "mana restored to full" and TR(c, {"health": ch(H / 2, H / 2)}) == "it changes nothing")

# ---- the narrator's requests and the outcome's facts, as the game hands them over
TOLD, FACTS = [], []
for title in ("Narration", "TradePassage"):
    real = getattr(stub, f"a_{title}")
    setattr(stub, f"a_{title}", lambda u, k, _real=real: (TOLD.append(u), _real(u, k))[1])


class Watched:
    """The console as the pack's handlers see it, each action_result's facts kept (the module is sealed; its outputs are put)."""
    def __getattr__(self, name):
        return getattr(uc, name)

    def action_result(self, message=None, *, facts=None):
        FACTS.append(dict(facts or {}))
        return uc.action_result(message, facts=facts)


inventory_actions.console = Watched()


def play(text: str, plan: list) -> list:
    """One line through the turn, the reader stubbed with `plan`: the narrator's requests it made."""
    store.save_player(ws.player)
    stub.plan = [dict(s) for s in plan]
    TOLD.clear()
    ws.halted = False
    ws.last_text = text
    ws.turn(text)
    stub.plan = None
    return list(TOLD)


def line_of(requests: list, start: str) -> str:
    for u in requests:
        m = re.search(re.escape(start) + r"[^\n]*", u)
        if m:
            return m.group(0)
    return ""


def give(c, mid, value=1):
    c.passives[:] = [p for p in c.passives if p.mechanic != mid]
    c.passives.append(Passive(id=f"perk-{mid}", name=mid.replace("_", " ").title(), description="d", tier=PowerTier.LIGHT, mechanic=mid, value=value))


def take(c, mid):
    c.passives[:] = [p for p in c.passives if p.mechanic != mid]


def snap(c) -> dict:
    return {p: pools.current(c, p) for p in pools.POOLS} | {"hunger": c.hunger}


def use(good: str, text: str, origin: str = "", plan: list | None = None, command: bool = False, **fracs) -> dict:
    """The acting character uses one `good` from their pack, its pools set first: what the narrator was told, what the player read,
    the outcome's facts, the pools and the count left."""
    c = me()
    c.inventory[:] = [i for i in c.inventory if i.good != good]
    item = inv.make_good(good, 1)
    if origin:
        item.origin = origin
    c.inventory.append(item)
    set_pools(c, **{"health": 1.0, "stamina": 1.0, "mana": 1.0, "hunger": 0.0, **fracs})
    was, m0, n0 = snap(c), ws.minutes, len(shown)
    rows0 = {id(x) for x in ledger.this_turn() + ledger.last()}
    FACTS.clear()
    if command:
        store.save_player(ws.player)
        TOLD.clear()
        ws.command(f"#useitem {G[good].name}")
        req = list(TOLD)
    else:
        req = play(text, plan or [{"kind": "use", "item": G[good].name}])
    c = me()
    return {"line": line_of(req, "The player uses"), "notes": [t for k, t in shown[n0:] if k == "note"], "was": was, "now": snap(c),
            "left": sum(i.quantity for i in c.inventory if i.good == good), "facts": list(FACTS), "minutes": ws.minutes - m0, "req": req,
            "refused": any(x.get("kind") == "refused" for x in ledger.this_turn() + ledger.last() if id(x) not in rows0)}


def kept(r: dict, kind: str, good: str) -> bool:
    """Refused with one of the kind's lines, the thing still in the pack, no pool and no hunger moved, nothing told used, and the
    outcome saying nothing was consumed."""
    said = lines_of(kind, thing=G[good].name)
    return (r["left"] == 1 and r["now"] == r["was"] and not r["line"] and bool(said & set(r["notes"])) and r["refused"]
            and any(f.get("consumed") is False for f in r["facts"]) and not any(f.get("consumed") for f in r["facts"]))


def why(r: dict) -> tuple:
    return r["line"], r["notes"][-3:], r["left"], r["facts"]


r = use("mana_tonic", "I drink the mana tonic.")
check("a mana tonic at full mana: refused with use_does_nothing's line and kept, nothing spent, the outcome not consumed",
      kept(r, "use_does_nothing", "mana_tonic"), why(r))
r = use("mana_tonic", "I drink the mana tonic.", mana=0.5)
check("...at half mana: used, told f889's words, mana rose", r["line"] == used_line("mana tonic: some mana restored.")
      and r["left"] == 0 and r["now"]["mana"] > r["was"]["mana"], why(r))
r = use("healing_draught", "I drink the healing draught.", health=(H - 0.4) / H)
check("a healing draught at 115.6 of 116 (shown full): refused and kept", kept(r, "use_does_nothing", "healing_draught"), why(r))
r = use("healing_draught", "I drink the healing draught.", health=(H - 1) / H)
check("...one shown point short: used, health restored to full", r["line"] == used_line("healing draught: health restored to full.")
      and r["left"] == 0, why(r))
r = use("trail_ration", "I eat a trail ration.")
check("a trail ration with full pools and no hunger: eaten, never refused (Q34: a thing eaten is not), told it changes nothing",
      r["left"] == 0 and not r["refused"] and r["line"] == used_line("trail ration: it changes nothing (stamina already "
      "full, health already full)."), why(r))
r = use("trail_ration", "I eat a trail ration.", hunger=40)
check("...when hungry: eaten, hunger eased", r["left"] == 0 and r["now"]["hunger"] < r["was"]["hunger"] and "hunger eased" in r["line"], why(r))

# the Symbiosis gift: only a new one is a change
c = me()
give(c, "symbiosis")
c.gift = {}
r = use("hearty_meal", "I eat the hearty meal.", origin="prey_animal")
gift = ", ".join(k.replace("_", " ") for k in world_perks.gift_for("prey_animal"))
check("a Symbiosis meal at full whose gift is new: eaten, the gift given and told", r["left"] == 0 and me().gift.get("family") == "prey_animal"
      and r["line"] == used_line(f"hearty meal: the prey animal's gift of {gift} until sleep; stamina already full; health already full."), why(r))
held = dict(me().gift)
r = use("hearty_meal", "I eat the hearty meal.", origin="prey_animal")
check("...the same gift already held, every pool full and no hunger: eaten (Q34), the gift as it was, not told again as given",
      r["left"] == 0 and not r["refused"] and me().gift == held and "gift" not in r["line"]
      and not any("Symbiosis" in n for n in r["notes"]), (why(r), me().gift))
r = use("hearty_meal", "I eat the hearty meal.", origin="predator")
check("...another family's gift while one is held: eaten, the new gift given", r["left"] == 0 and me().gift.get("family") == "predator", why(r))
r = use("hearty_meal", "I eat the hearty meal.", origin="predator", hunger=50)
check("...the same gift held but hungry: eaten for the hunger, the gift not told again as given",
      r["left"] == 0 and "hunger eased" in r["line"] and "gift" not in r["line"] and not any("Symbiosis" in n for n in r["notes"]), why(r))
c = me()
take(c, "symbiosis")
c.gift = {}

# a thing with no use the game knows: the torch
r = use("torch", "I light my torch.")
check("a torch: refused with use_kept's line and kept", kept(r, "use_kept", "torch"), why(r))
r = use("torch", "I light my torch.", health=0.3)
check("...hurt or not: a torch restores nothing, so use_kept, never use_does_nothing", kept(r, "use_kept", "torch"), why(r))

# #useitem, the pack's Use button
r = use("healing_draught", "", command=True)
check("#useitem at full health: refused and kept, the outcome not consumed", kept(r, "use_does_nothing", "healing_draught"), why(r))
r = use("healing_draught", "", command=True, health=0.5)
check("...hurt: used as before", r["left"] == 0 and r["now"]["health"] > r["was"]["health"]
      and any(f.get("consumed") is True for f in r["facts"]), why(r))

# a returned item from a compound line, at full health: refused, back in the pack where it was
c = me()
first, returned = (inv.make_good("healing_draught", 3) for _ in range(2))
first.source, returned.source = "shop", "from my sister"
c.inventory[:] = [i for i in c.inventory if i.good != "healing_draught"] + [first, returned]
set_pools(c, health=1.0)
step = ActionIntent(kind="use", item="draught")
step._compound_returned_lots = [returned.uid]
NARR, n0 = [], len(shown)
with patch.object(ws, "narrate", side_effect=lambda e, t="": NARR.append(str(e))), patch.object(ws, "frugal_save", return_value=False):
    tried(ws.on_use, step, "I use the draught myself.")
packed = [i for i in me().inventory if i.good == "healing_draught"]
check("a returned item from a compound line at full health: refused, both lots as they were and in their places",
      [(i.uid, i.quantity) for i in packed] == [(first.uid, 3), (returned.uid, 3)] and not NARR
      and bool(lines_of("use_does_nothing", thing="healing draught") & {t for k, t in shown[n0:] if k == "note"}), (packed, NARR))
set_pools(c, health=0.5)
with patch.object(ws, "narrate", side_effect=lambda e, t="": NARR.append(str(e))), patch.object(ws, "frugal_save", return_value=False):
    tried(ws.on_use, step, "I use the draught myself.")
check("...hurt: the returned lot is the one used", (first.quantity, returned.quantity) == (3, 2) and NARR, (first.quantity, returned.quantity, NARR))
c.inventory[:] = [i for i in c.inventory if i.good != "healing_draught"]

# ---- a healing ability outside a fight
c = me()
mend = Ability(id="first_aid", name="Mend", description="Heals a wound.", effect="healing", tier="light", reach="extended",
               context="both", resource="stamina", cost=5, cooldown=0)
soothe = Ability(id="soothe", name="Soothe", description="A cool word that eases hurts.", effect="healing", tier="light", reach="extended",
                 context="both", resource="mana", cost=5, cooldown=0)
dress = Ability(id="field_dressing", name="Field Dressing", description="Binds a wound in the field.", effect="utility", tier="moderate",
                reach="self", context="out_of_combat", resource="stamina", cost=5, cooldown=0, field_use="treat")
herbs = Ability(id="herb_lore", name="Herb Lore", description="Poultices from what grows nearby.", effect="utility", tier="moderate",
                reach="self", context="out_of_combat", resource="mana", cost=5, cooldown=0, field_use="treat")
mine = (mend, soothe, dress, herbs)
c.actives[:] = [a for a in c.actives if a.id not in {a.id for a in mine}] + list(mine)
c.prepared = list(dict.fromkeys(list(c.prepared) + [a.id for a in mine]))


def ability(ab, text: str = "", plan: list | None = None, target: str = "", **fracs) -> dict:
    c = me()
    set_pools(c, **{"health": 1.0, "stamina": 1.0, "mana": 1.0, "hunger": 0.0, **fracs})
    ws.fld.get("cd", {}).clear()
    was, m0, n0 = snap(c), ws.minutes, len(shown)
    rows0 = {id(x) for x in ledger.this_turn() + ledger.last()}
    req = play(text or f"I use {ab.name}.", plan or [{"kind": "ability", "ability": ab.id, **({"target": target} if target else {})}])
    c = me()
    return {"line": line_of(req, "Outside of any fight"), "notes": [t for k, t in shown[n0:] if k == "note"], "was": was, "now": snap(c),
            "minutes": ws.minutes - m0, "ready_in": ws.field_ready_in(ab), "req": req,
            "refused": any(x.get("kind") == "refused" for x in ledger.this_turn() + ledger.last() if id(x) not in rows0)}


def held_back(r: dict, ab) -> bool:
    """Refused with one of heal_does_nothing's lines: no pool moved, no minute passed, no cooldown, nothing told used."""
    return (bool(lines_of("heal_does_nothing", ability=ab.name) & set(r["notes"])) and r["now"] == r["was"] and r["minutes"] == 0
            and r["ready_in"] == 0 and not r["line"] and not any("too drained" in u for u in r["req"]) and r["refused"])


def wh(r: dict) -> tuple:
    return r["line"], r["notes"][-3:], r["minutes"], r["ready_in"], {p: round(r["now"][p] - r["was"][p], 2) for p in pools.POOLS}


r = ability(mend)
check("a healing ability at full health: refused, no cost, no clock, no cooldown", held_back(r, mend), wh(r))
r = ability(soothe, mana=0.0)
check("...paid in mana with too little of it: refused as doing nothing, never 'too drained'", held_back(r, soothe), wh(r))
r = ability(mend, health=0.3)
check("...hurt: used, health rose, its cost paid and its cooldown started", r["line"] == "Outside of any fight, the player uses Mend: some health restored."
      and r["now"]["health"] > r["was"]["health"] and r["now"]["stamina"] < r["was"]["stamina"] and r["ready_in"] > 0, wh(r))
with patch("engine.mercy.heal", return_value="the grey wolf"):
    r = ability(mend, target="fallen:wolf_1")
check("a heal on a fallen creature at full health: unchanged, the creature wakes and the cost is paid",
      "The grey wolf wakes as the wound closes." in r["line"] and r["now"]["stamina"] < r["was"]["stamina"], wh(r))

# ---- a field treatment
c = me()
c.companions = []
r = ability(dress)
check("a field treatment at full health and stamina: refused before any time passes, nothing spent, no cooldown", held_back(r, dress), wh(r))
c = me()
c.inventory[:] = [i for i in c.inventory if i.good != "mana_tonic"] + [inv.make_good("mana_tonic", 1)]
r = ability(dress, plan=[{"kind": "ability", "ability": dress.id}, {"kind": "use", "item": "mana tonic"}],
            text="I tend my wounds, then drink the mana tonic.", mana=0.5)
check("...and the line's later step still runs: the treatment refused, the tonic after it drunk at half mana",
      held_back({**r, "now": {**r["now"], "mana": r["was"]["mana"]}}, dress) and r["now"]["mana"] > r["was"]["mana"]
      and not any(i.good == "mana_tonic" for i in me().inventory), wh(r))
r = ability(herbs, stamina=0.5)
check("a field treatment paid in mana, at full health but tired: done, stamina rose, told the measured change",
      r["now"]["stamina"] > r["was"]["stamina"] and r["line"].endswith("some stamina restored; health already full.")
      and "bind and tend" not in r["line"] and herbs.description not in r["line"], wh(r))
r = ability(dress, stamina=0.5)
check("a field treatment paid in stamina, at full health though tired: refused, its cost no less than what it gives back", held_back(r, dress), wh(r))
with patch("engine.pools.reference_pool", return_value=1.0):   # a cost far below what the treatment gives back
    r = ability(dress, stamina=0.5)
check("...but paid in stamina with a cost below what it gives back (the cost is a share of a reference pool, the gain of the "
      "character's own): done, the shown stamina rose", round(r["now"]["stamina"]) > round(r["was"]["stamina"]) and r["minutes"] > 0
      and not r["refused"], wh(r))
c = me()
c.companions = [Companion(id="w", name="Grey", creature="wolf", fallen=True), Companion(id="x", name="Bones", dead=True)]
store.save_player(ws.player)
r = ability(dress)
check("...at full health and stamina with a companion fallen: done, the companion up, the dead one not",
      not me().companions[0].fallen and me().companions[1].dead and "Grey" in r["line"] and r["minutes"] > 0, wh(r))
c = me()
c.companions = [Companion(id="x", name="Bones", dead=True)]
r = ability(dress)
check("...a dead companion is not a fallen one: at full, refused", held_back(r, dress), wh(r))
c.companions = []
r = ability(dress, health=0.4)
check("...hurt: done, told what it mended and not 'They bind and tend wounds', the player's note as before",
      re.search(r"(some health restored|health restored to full)", r["line"]) is not None and "bind and tend" not in r["line"]
      and r["now"]["health"] > r["was"]["health"] and "You tend your wounds." in r["notes"], wh(r))
with patch("engine.mercy.heal", return_value="the grey wolf"):
    r = ability(dress, target="fallen:wolf_1")
check("a treatment of a fallen creature at full health: unchanged, the creature wakes, the cost paid and the cooldown started",
      "The grey wolf wakes as the wound closes." in r["line"] and r["now"]["stamina"] < r["was"]["stamina"] and r["ready_in"] > 0, wh(r))

# ---- a hire's tending of the player
priest = {"id": "h1", "name": "Aldo Venn", "role": "priest", "level": 6, "permanent": True, "rank": "E", "kind": "adventurer"}


def tending(frac: float, pct: float | None = None) -> dict:
    state = ws.player_of(ws.acting)
    state.party, state.party_mode = [dict(priest)], "with"
    set_pools(state.character, health=frac)
    m, was, m0, n0, rows0 = state.party[0], pools.current(state.character, "health"), ws.minutes, len(shown), len(ledger.this_turn())
    if pct is None:
        fact = tried(ws.tend_member, m)
    else:
        with patch.object(techniques, "tend_pct", return_value=pct):
            fact = tried(ws.tend_member, m)
    rows = [row for row in ledger.this_turn()[rows0:] if row.get("kind") == "tended"]
    return {"fact": fact, "notes": [t for k, t in shown[n0:] if k == "note"], "minutes": ws.minutes - m0, "rows": rows,
            "gained": pools.current(state.character, "health") - was, "tended_at": m.get("tended_at")}


r = tending(0.5, pct=0.5)                         # half of 116 short, a half percent of it to give: no whole point
check("a hire's tending that would give back no whole point: nothing to tend, no time, no '+0 health', no 'feel better'",
      r["notes"] == ["Aldo looks you over. Nothing needs tending."] and r["minutes"] == 0 and not r["rows"] and r["gained"] == 0
      and r["fact"] == "The player needed no treatment. You looked them over. No health was restored." and r["tended_at"] is None, r)
r = tending(0.5)
check("...one that would: tended as before, a whole point or more, its time spent", r["gained"] >= 1 and r["minutes"] > 0 and r["rows"]
      and any(re.search(r"\+[1-9]\d* health", n) for n in r["notes"]), r)
ws.player_of(ws.acting).party = []

# ---- a refused use leaves the move after it to run
r = use("healing_draught", "I drink the draught and walk to the guild hall.",
        plan=[{"kind": "use", "item": "healing draught"}, {"kind": "move", "destination": "guild_house"}])
check("a refused use leaves the move after it to run: kept, and the walk made", kept(r, "use_does_nothing", "healing_draught")
      and ws.player_of(ws.acting).location == "guild_house", (why(r), ws.player_of(ws.acting).location))

# ---- a second character: the acting one's own pools decide, never the scene's player's
first = ws.player
store.save_player(first)
second = simlib.stood_beside(ws, "another")
second.character.inventory[:] = [inv.make_good("healing_draught", 1)]
set_pools(second.character, health=1.0)
set_pools(first.character, health=0.4)
first_before, NARR = first.character.model_dump(), []
with patch.object(type(ws), "acting", property(lambda s: "another")), \
        patch.object(ws, "narrate", side_effect=lambda e, t="": NARR.append(str(e))), patch.object(ws.store, "save_player"):
    tried(ws.on_use, ActionIntent(kind="use", item="healing draught"), "I drink the healing draught.")
check("a second character at full while the first is hurt: their draught refused and kept, the first untouched",
      sum(i.quantity for i in second.character.inventory if i.good == "healing_draught") == 1 and not NARR
      and first.character.model_dump() == first_before, (NARR, second.character.inventory))
set_pools(second.character, health=0.4)
set_pools(first.character, health=1.0)
with patch.object(type(ws), "acting", property(lambda s: "another")), \
        patch.object(ws, "narrate", side_effect=lambda e, t="": NARR.append(str(e))), patch.object(ws.store, "save_player"):
    tried(ws.on_use, ActionIntent(kind="use", item="healing draught"), "I drink the healing draught.")
check("...and the other way round: the hurt second character's draught used, though the scene's player is full",
      not any(i.good == "healing_draught" for i in second.character.inventory) and pools.current(second.character, "health") > 0.4 * H
      and NARR == [used_line("healing draught: some health restored.")], (NARR, pools.current(second.character, "health")))
del ws.player_of
ws.player = first
store.save_player(first)

# ---- data_check: a food declares what it restores
GP = data_check.goods_problems
check("goods.yaml as shipped: every food declares what it restores", GP() == [], GP())
foods = [{"id": "gruel", "name": "gruel", "kind": "food", "price": 1, "feeds": 20},
         {"id": "broth", "name": "broth", "kind": "food", "price": 1, "feeds": 20, "restores": {}},
         {"id": "crust", "name": "crust", "kind": "food", "price": 1, "feeds": 20, "restores": {"stamina": 0}},
         {"id": "stew", "name": "stew", "kind": "food", "price": 1, "feeds": 20, "restores": {"stamina": 10}},
         {"id": "salve", "name": "salve", "kind": "consumable", "price": 1}]
p = GP(foods)
check("...a food with no restores, with empty restores, or with a share of 0 is named; one that restores, and a consumable, are not",
      len(p) == 3 and all(any(f in x for x in p) for f in ("gruel", "broth", "crust")) and not any("stew" in x or "salve" in x for x in p), p)

# ---- last, the found case (c248 R01-k012, k097): a healing draught and a bandage at full health
r = use("healing_draught", "Drink the green one.")
check("a healing draught at full health (k012): refused and kept, nothing told used", kept(r, "use_does_nothing", "healing_draught")
      and not any("The player uses" in u for u in r["req"]), why(r))
r = use("bandage", "Use the bandage on myself.")
check("a bandage at full health (k097): refused and kept, nothing told used", kept(r, "use_does_nothing", "bandage")
      and not any("The player uses" in u for u in r["req"]), why(r))
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
