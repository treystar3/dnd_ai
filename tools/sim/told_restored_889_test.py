"""(f889) Every restoration the narrator is told is the measured change (docs/design/77_engine_fault_fixes.md, fault 6; found by c248:
"Drink the green one." and "Use the bandage on myself" at full health used them up and the narrator was told "restoring health").
engine/pools.py told_restored says what a restoration changed, from each pool's before and after: a pool that rose is restored, some or
to full; one that was full says so; one neither raised nor full says nothing; hunger that fell is eased; the Symbiosis gift is a change
done; with nothing done, "it changes nothing". Where the engine measured the effect the narrator is told the change and not the thing's
description of what it does. Held here, through the real handlers and the narrator's request as the stub receives it, the class away
from the found case first:
- told_restored itself: each clause, the joins, the gift, a pure function of what it is handed;
- a use from the pack: a mana tonic at full mana and at half; a trail ration when tired and when not; food when not hungry and when
  hungry; a healing draught at 40, 99 and 100 percent; the Symbiosis gift with every pool full (done, never "changes nothing");
  Frugal Hands' clause kept; a second character's draught raises and tells that character's pools, the first's untouched, by the
  turn and with the scene's player left the first (checklist 8);
- an inn's meal and drink: an ale when hurt (a drink's health share is 0: nothing of health), a meal at full, by the shipping path and
  the typed-trade one, the player's receipt word for word as before; trade_narration.purchase with and without `told`;
- a healing ability outside a fight at full and when hurt, its cost and cooldown as before, and another branch keeping its description;
- a healer after a fight: only a hire hurt (no "the player's wounds"), the player hurt, both;
- last, the found case: a bandage at full health.
Run: python tools/sim/told_restored_889_test.py"""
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
from core.models import Ability, Passive, PowerTier
from engine import inventory as inv, ledger, money, needs, pools, world_perks
from llm.contracts import ActionIntent
from scenes import trade_narration

needs.N.update(hunger_per_hour=0, fatigue_per_hour=0, fight={"hunger": 0, "fatigue": 0})     # the meters hold still: each case sets them

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


def tried(f, *a, **k):
    """f(*a, **k), or the fault as text: what is not built yet fails its check, never the run."""
    try:
        return f(*a, **k)
    except Exception as e:                            # noqa: BLE001
        return f"{type(e).__name__}: {e}"


# ---- told_restored itself
g = simlib.campaign("told_restored_889", seed=9, location="tilted_plough")
ws, store = g.scene, g.store
ws.enter("tilted_plough")
ws.wildlife = None
ws.maybe_encounter = lambda *a, **k: False                 # no meeting: what the line does is the point
me = lambda: ws.player_of(ws.acting).character
c = me()
H, S, M = (pools.maximum(c, p) for p in ("health", "stamina", "mana"))
TR = getattr(pools, "told_restored", None)
told = lambda *a, **k: tried(TR, *a, **k) if TR else "told_restored is not built"
ch = lambda b, a: {"before": b, "after": a}


def unit(name: str, changes: dict, want: str, gift: str = "") -> None:
    got = told(c, changes, gift)
    check(name, got == want, got)


unit("told_restored: a pool that rose short of its top is 'some <pool> restored'", {"health": ch(H / 2, H * 0.8)}, "some health restored")
unit("...one raised to its top is 'restored to full'", {"mana": ch(M / 2, M)}, "mana restored to full")
unit("...one that was full: nothing done, it says so", {"health": ch(H, H)}, "it changes nothing (health already full)")
unit("...one neither raised nor full says nothing", {"health": ch(H / 2, H / 2)}, "it changes nothing")
unit("...hunger that fell is eased", {"hunger": ch(60.0, 20.0)}, "hunger eased")
unit("...hunger that did not fall says nothing", {"hunger": ch(0.0, 0.0)}, "it changes nothing")
unit("...each change and then each full pool, joined by '; '", {"stamina": ch(S / 5, S / 2), "health": ch(H, H), "hunger": ch(30.0, 0.0)},
     "some stamina restored; hunger eased; health already full")
unit("...several full pools with nothing done: one list in brackets", {"stamina": ch(S, S), "health": ch(H, H)},
     "it changes nothing (stamina already full, health already full)")
unit("...the gift is a change done, its clause as handed", {"health": ch(H, H)}, "the boar's gift (rending); health already full",
     "the boar's gift (rending)")
unit("...nothing at all: it changes nothing", {}, "it changes nothing")
before_c, before_changes = c.model_dump(), {"health": ch(H / 2, H * 0.8), "hunger": ch(50.0, 10.0)}
again = [told(c, dict(before_changes)) for _ in range(2)]
check("...a pure function: the same answer twice, the character and the changes untouched",
      again[0] == again[1] == "some health restored; hunger eased" and c.model_dump() == before_c
      and before_changes == {"health": ch(H / 2, H * 0.8), "hunger": ch(50.0, 10.0)}, again)

# ---- the narrator's requests, as the stub receives them
TOLD = []
for title in ("Narration", "TradePassage"):
    real = getattr(stub, f"a_{title}")
    setattr(stub, f"a_{title}", lambda u, k, _real=real: (TOLD.append(u), _real(u, k))[1])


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
    """The sentence of the narrator's requests that begins with `start`, to its end, or ''."""
    for u in requests:
        m = re.search(re.escape(start) + r"[^\n]*", u)
        if m:
            return m.group(0)
    return ""


def set_pools(c, **fracs):
    for pool, f in fracs.items():
        if pool == "hunger":
            c.hunger = float(f)
        else:
            setattr(c, pool, pools.maximum(c, pool) * f)


def give(c, mid, value=1):
    c.passives[:] = [p for p in c.passives if p.mechanic != mid]
    c.passives.append(Passive(id=f"perk-{mid}", name=mid.replace("_", " ").title(), description="d", tier=PowerTier.LIGHT, mechanic=mid, value=value))


def take(c, mid):
    c.passives[:] = [p for p in c.passives if p.mechanic != mid]


def use(good: str, text: str, origin: str = "", **fracs) -> dict:
    """The acting character uses one `good` from their pack, its pools set first: what the narrator was told of it, and each pool."""
    c = me()
    c.inventory[:] = [i for i in c.inventory if i.good != good]
    item = inv.make_good(good, 1)
    if origin:
        item.origin = origin
    c.inventory.append(item)
    set_pools(c, **{"health": 1.0, "stamina": 1.0, "mana": 1.0, "hunger": 0.0, **fracs})
    was = {p: pools.current(c, p) for p in pools.POOLS} | {"hunger": c.hunger}
    req = play(text, [{"kind": "use", "item": inv.GOODS[good].name}])
    c = me()
    now = {p: pools.current(c, p) for p in pools.POOLS} | {"hunger": c.hunger}
    return {"line": line_of(req, "The player uses"), "was": was, "now": now, "left": sum(i.quantity for i in c.inventory if i.good == good),
            "req": req}


def says(r: dict, words: str) -> bool:
    return r["line"] == f"The player uses the {words}"


def no_description(r: dict, good: str) -> bool:
    return bool(r["line"]) and inv.GOODS[good].description not in r["line"]


r = use("mana_tonic", "I drink the mana tonic.")
check("a mana tonic at full mana: told it changes nothing, mana already full; used up", says(r, "mana tonic: it changes nothing (mana already full).")
      and r["left"] == 0 and r["now"]["mana"] == r["was"]["mana"], r["line"])
check("...and no catalog description where the effect was measured", no_description(r, "mana_tonic"), r["line"])
r = use("mana_tonic", "I drink the mana tonic.", mana=0.5)
check("a mana tonic at half: some mana restored, and it rose", says(r, "mana tonic: some mana restored.") and r["now"]["mana"] > r["was"]["mana"],
      (r["line"], r["was"]["mana"], r["now"]["mana"]))
r = use("trail_ration", "I eat a trail ration.", stamina=0.2)
check("a trail ration when tired: some stamina restored, health already full (no health told restored)",
      says(r, "trail ration: some stamina restored; health already full."), r["line"])
r = use("trail_ration", "I eat a trail ration.")
check("a trail ration when not tired nor hungry: it changes nothing, both pools full",
      says(r, "trail ration: it changes nothing (stamina already full, health already full)."), r["line"])
r = use("venison", "I eat the venison.")
check("food when not hungry, every pool full: it changes nothing, no 'hunger eased'",
      says(r, "venison: it changes nothing (health already full, stamina already full)."), r["line"])
r = use("venison", "I eat the venison.", health=0.5, stamina=0.5, hunger=60)
check("food when hungry and worn: both pools rose and hunger eased, nothing told full",
      says(r, "venison: some health restored; some stamina restored; hunger eased.") and r["now"]["hunger"] < r["was"]["hunger"]
      and no_description(r, "venison"), r["line"])
r = use("healing_draught", "I drink the green one.", health=0.4)
check("a healing draught at 40 percent: some health restored", says(r, "healing draught: some health restored.")
      and r["now"]["health"] > r["was"]["health"], r["line"])
r = use("healing_draught", "I drink the green one.", health=0.99)
check("...at 99 percent: health restored to full", says(r, "healing draught: health restored to full.")
      and r["now"]["health"] == pools.maximum(me(), "health"), r["line"])
r = use("healing_draught", "I drink the green one.")
check("...at 100 percent: it changes nothing, health already full; still used up (Q24 is its own feature)",
      says(r, "healing draught: it changes nothing (health already full).") and r["left"] == 0, r["line"])
check("...and never the draught's description", no_description(r, "healing_draught"), r["line"])

# the Symbiosis gift with every pool full: told as done, never "changes nothing"
c = me()
give(c, "symbiosis")
r = use("hearty_meal", "I eat the hearty meal.", origin="prey_animal")
gift = ", ".join(k.replace("_", " ") for k in world_perks.gift_for("prey_animal"))
check("Symbiosis with every pool full: the gift told as done, the full pools after it, no 'changes nothing'",
      says(r, f"hearty meal: the prey animal's gift ({gift}); stamina already full; health already full.")
      and me().gift.get("family") == "prey_animal",
      r["line"])
c = me()
take(c, "symbiosis")
c.gift = {}

# Frugal Hands' clause kept
give(c, "frugal_hands", 100)
r = use("healing_draught", "I drink the healing draught.", health=0.5)
check("Frugal Hands: its clause kept after the measured change, and one is still left",
      r["line"].startswith("The player uses the healing draught: some health restored")
      and "somehow there is still one left (Frugal Hands)." in r["line"] and r["left"] == 1, (r["line"], r["left"]))
take(me(), "frugal_hands")

# ---- an inn's meal and drink
keeper = next(n for n in ws.present if n.role == "innkeeper")
label = keeper.label(ws.acting)


def buy(ware: str, text: str, typed: bool, **fracs) -> dict:
    """One meal or drink bought at the inn: by a typed line through the turn on the shipping path; on the typed-trade path by the
    purchase handler itself (a typed line there first needs a seller's quote, trade_narration_c132's way). The narrator's requests and
    what the player read."""
    kept = inv.RULES["bind_typed_trades"]
    inv.RULES["bind_typed_trades"] = typed
    try:
        c = me()
        c.coins = 5000
        set_pools(c, **{"health": 1.0, "stamina": 1.0, "mana": 1.0, "hunger": 0.0, **fracs})
        was = {p: pools.current(c, p) for p in pools.POOLS} | {"hunger": c.hunger}
        n0 = len(shown)
        if typed:
            store.save_player(ws.player)
            TOLD.clear()
            ws.buy_ware(keeper, next(w for w in ws.wares_of(keeper) if w.id == ware), text)
            req = list(TOLD)
        else:
            req = play(text, [{"kind": "buy", "ware": ware, "target": keeper.id, "count": 1, "item": "", "summary": "a purchase"}])
        c = me()
        now = {p: pools.current(c, p) for p in pools.POOLS} | {"hunger": c.hunger}
        return {"req": req, "read": [t for k, t in shown[n0:] if k == "narrate"], "was": was, "now": now, "paid": 5000 - c.coins}
    finally:
        inv.RULES["bind_typed_trades"] = kept


ware_name = {w.id: w.name for w in ws.wares_of(keeper)}
r = buy("ale", "I buy a mug of ale.", False, health=0.5)
fact = line_of(r["req"], "They drink")
check("an ale when hurt (the shipping path): told what it changed, and nothing of health (a drink's health share is 0)",
      fact == "They drink: it changes nothing (stamina already full). Describe the exchange." and r["now"]["health"] == r["was"]["health"],
      (fact, r["req"][:1]))
r = buy("meal", "I buy a hot meal.", False)
fact = line_of(r["req"], "They eat")
check("a meal at full (the shipping path): told it changes nothing, both pools full, no 'feel restored'",
      fact == "They eat: it changes nothing (stamina already full, health already full). Describe the exchange."
      and not any("feel restored" in u for u in r["req"]), fact)
r = buy("meal", "I buy a hot meal.", True)
fact = line_of(r["req"], "They eat")
receipt = trade_narration._receipt("purchase", seller=label, item=ware_name["meal"], amount=money.words(r["paid"])) + " You eat and feel restored."
check("a meal at full (the typed-trade path): the narrator told what it changed",
      fact == "They eat: it changes nothing (stamina already full, health already full).", (fact, r["req"][:1]))
check("...and the player's receipt word for word as before", r["paid"] > 0 and any(receipt in t for t in r["read"]), (receipt, r["read"]))
r = buy("ale", "I buy a mug of ale.", True, stamina=0.5, hunger=40)
fact = line_of(r["req"], "They drink")
receipt = trade_narration._receipt("purchase", seller=label, item=ware_name["ale"], amount=money.words(r["paid"])) + " You drink."
check("an ale when worn and hungry (typed): some stamina restored and hunger eased; the receipt as before",
      fact == "They drink: some stamina restored; hunger eased." and any(receipt in t for t in r["read"]), (fact, r["read"]))
plain = trade_narration.purchase("the innkeeper", "a hot meal", 15, "They eat and feel restored.")
toldp = tried(trade_narration.purchase, "the innkeeper", "a hot meal", 15, "They eat and feel restored.", told="They eat: hunger eased.")
fifteen = money.words(15)
check("trade_narration.purchase: without `told`, today's brief and receipt",
      str(plain) == f"The purchase is complete. The player paid {fifteen} to the innkeeper for a hot meal. They eat and feel restored."
      and plain.public == f"You pay the innkeeper {fifteen} for a hot meal. You eat and feel restored.", (str(plain), plain.public))
check("...with `told`, the narrator's brief takes it and the receipt is the same",
      str(toldp).endswith("for a hot meal. They eat: hunger eased.") and toldp.public == plain.public
      and toldp.terms == plain.terms, (str(toldp), getattr(toldp, "public", "")))
check("...(built)", hasattr(toldp, "public"), toldp)

# ---- a healing ability outside a fight
c = me()
mend = Ability(id="first_aid", name="Mend", description="Heals a wound.", effect="healing", tier="light", reach="extended",
               context="both", resource="stamina", cost=5, cooldown=0)
knack = Ability(id="steady_hands", name="Steady Hands", description="Sure fingers at the bench.", effect="crafting", tier="light",
                reach="self", context="out_of_combat", resource="stamina", cost=5, cooldown=0)
c.actives[:] = [a for a in c.actives if a.id not in (mend.id, knack.id)] + [mend, knack]
c.prepared = list(dict.fromkeys(list(c.prepared) + [mend.id, knack.id]))


def heal(**fracs) -> dict:
    c = me()
    set_pools(c, **{"health": 1.0, "stamina": 1.0, "mana": 1.0, "hunger": 0.0, **fracs})
    was = {p: pools.current(c, p) for p in pools.POOLS}
    req = play("I use Mend on myself.", [{"kind": "ability", "ability": mend.id}])
    c = me()
    return {"line": line_of(req, "Outside of any fight"), "was": was, "now": {p: pools.current(c, p) for p in pools.POOLS},
            "ready_in": ws.field_ready_in(mend)}


r_full = heal()
check("a healing ability at full: told it changes nothing, health already full, and not its description",
      r_full["line"] == "Outside of any fight, the player uses Mend: it changes nothing (health already full).", r_full["line"])
r_hurt = heal(health=0.3)
check("...when hurt: some health restored, and it rose", r_hurt["line"] == "Outside of any fight, the player uses Mend: some health restored."
      and r_hurt["now"]["health"] > r_hurt["was"]["health"], r_hurt["line"])
spent = [round(r["was"]["stamina"] - r["now"]["stamina"], 3) for r in (r_full, r_hurt)]
check("...its cost and its cooldown as before, full or hurt: the same cost paid, the cooldown started",
      spent[0] > 0 and spent[0] == spent[1] and r_full["ready_in"] > 0 and r_hurt["ready_in"] > 0, (spent, r_full["ready_in"], r_hurt["ready_in"]))
set_pools(me(), stamina=1.0)
req = play("I use Steady Hands to craft a better hilt.", [{"kind": "ability", "ability": knack.id}])
check("another branch's line as before: the crafting knack keeps its description",
      line_of(req, "Outside of any fight") == "Outside of any fight, the player uses Steady Hands: Sure fingers at the bench. Their next piece of "
      "work will be better for it.", line_of(req, "Outside of any fight"))

# ---- a healer after a fight
priest = {"id": "h1", "name": "Aldo Venn", "role": "priest", "level": 6, "permanent": True, "rank": "E", "kind": "adventurer"}
hire = {"id": "h2", "name": "Bryn Tor", "role": "fighter", "level": 6, "permanent": True, "rank": "E", "kind": "adventurer"}


def tend(player_frac: float, hire_frac: float, two: bool = False) -> tuple:
    state = ws.player_of(ws.acting)
    state.party = [dict(priest), dict(hire, hp_frac=hire_frac, hp_at=ws.minutes)] + (
        [dict(hire, id="h3", name="Cara Fenn", hp_frac=hire_frac, hp_at=ws.minutes)] if two else [])
    state.party_mode = "with"
    set_pools(state.character, health=player_frac)
    for row in ledger.this_turn():
        row["told"] = True
    TOLD.clear()
    did = ws.tend_after_fight()
    ws.narrate("The fight is over.")
    return did, line_of(TOLD, "After the fight"), pools.current(state.character, "health")


did, said, hp = tend(1.0, 0.4)
check("a healer after a fight with only a hire hurt: the hire's wounds, never the player's", did
      and said == "After the fight, Aldo Venn tended Bryn Tor's wounds.", said)
did, said, hp = tend(0.3, 0.4)
check("...with the player hurt too: the player's wounds and the hire's, as before", did
      and said == "After the fight, Aldo Venn tended the player's wounds and Bryn Tor's.", said)
did, said, hp = tend(0.3, 1.0)
check("...with only the player hurt: the player's wounds, as before", did and said == "After the fight, Aldo Venn tended the player's wounds.", said)
did, said, hp = tend(1.0, 0.4, two=True)
check("...two hires hurt, the player whole: each hire's own possessive", did
      and said == "After the fight, Aldo Venn tended Bryn Tor's and Cara Fenn's wounds.", said)
did, said, hp = tend(0.3, 0.4, two=True)
check("...and with the player hurt too", did
      and said == "After the fight, Aldo Venn tended the player's wounds and Bryn Tor's and Cara Fenn's.", said)
ws.player_of(ws.acting).party = []

# ---- a second character's draught: theirs raised and told, the first's untouched
first = ws.player
store.save_player(first)
second = simlib.stood_beside(ws, "another")
both = ws.player_of
ws.player_of = lambda who: first if who == first.character.id else both(who)    # both records the scene's, by id
ws.player = second                                                             # the second character's line
set_pools(first.character, health=0.5)
first_before = first.character.model_dump()
r = use("healing_draught", "I drink the healing draught.", health=0.4)
check("a second character's draught (their line): their health rose and is told, the first's untouched",
      says(r, "healing draught: some health restored.") and r["now"]["health"] > r["was"]["health"]
      and first.character.model_dump() == first_before, r["line"])
ws.player = first
# the scene's player left the first: the acting character's own pools, never the scene's player's (checklist 8)
second.character.inventory[:] = [inv.make_good("healing_draught", 1)]
set_pools(second.character, health=0.4)
set_pools(first.character, health=0.5)                                         # hurt too: a draught on the wrong one would show
first_before, s0 = first.character.model_dump(), pools.current(second.character, "health")
EVENTS = []
with patch.object(type(ws), "acting", property(lambda s: "another")), \
        patch.object(ws, "narrate", side_effect=lambda e, t="": EVENTS.append(str(e))), patch.object(ws.store, "save_player"):
    tried(ws.on_use, ActionIntent(kind="use", item="healing draught"), "I drink the healing draught.")
check("...the acting character's draught with the scene's player another: theirs raised and told, the scene player's untouched",
      pools.current(second.character, "health") > s0 and first.character.model_dump() == first_before
      and EVENTS == ["The player uses the healing draught: some health restored."], (EVENTS, s0, pools.current(second.character, "health")))
del ws.player_of
ws.player = first
store.save_player(first)

# ---- last, the found case: a bandage at full health
r = use("bandage", "Use the bandage on myself.")
check("a bandage at full health (k097): told it changes nothing, health already full; no 'restoring health', no description",
      says(r, "bandage: it changes nothing (health already full).") and not any("restoring" in u for u in r["req"]) and no_description(r, "bandage"),
      r["line"])
g.close()

print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
