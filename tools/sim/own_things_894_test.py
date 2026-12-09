"""(f894) A thing the player holds is named by its code and used, not made again (docs/design/77 "f894 alone", approved by the owner
on 2026-12-08 with A1). The act's ruling was asked to name a thing it uses as a need, "carried or not", and every such need was made
new at the place: "I use my healing draught to clean the wound" made a second draught on the ground and told the narrator the world
now held it, the pack untouched; "I pry the lid open with my sword" made "the my sword". Behind act.yaml held_codes (shipped off), the
acting character's worn, packed and key things are TARGETS rows h1..hN of kind "held", read through holding.reach alone (c267, A1);
the ruling names them in `uses`; owned_act.held turns those codes, and things in hand by their o code, into used things; resolve
stands an act on that use when nothing else carries it.
Held here, each case alone in a fresh game, the key switched in act.A as f888's tests switch candidates.I, through ws.on_other as
carried_706 drives it, reading the page, the narrator's words, what was made and the pack:
- key off: the request, the instructions and the grammar of a plain and a scoped ask are byte for byte the hashes taken from the code
  before the build (a character with worn gear, a pack of goods, key items and a thing in hand, in a place with a person, a part and
  a thing); no h row; every line of the plan's key-off row as today, the in-hand lines among them
- key on: the rows for worn, packed and key things, by the acting character's id (a second character's are theirs), worn in slot
  order, refs, a "#2" by position, states, lines, the caps; the uses grammar holds the h codes and no change variant names one; the
  request's CHARACTER line carries no gear; the held instructions; the kept key marked
- key on, a stubbed ruling with the code in `uses`: every row of the plan's table; nothing made; the moment with the plain name; the
  held_used line; the narrator told only the use; a change aimed at an h code dropped and told as not happening; the code and a need
  of the same name: the need made as today; the wall torch made; a thing in hand with a change aimed at it, kept or dropped: as today
- the rolled act whose fail breaks, with no bearer and with a bearer in hand: rolled with time_lost, a failed roll tells the narrator
  nothing broke, the kept ruling still holds the model's fail, and a retype reaches the same with no model call
- kept rulings: typed again, no model call; the thing used up or moved between, asked again; one kept with the key off not reused
  with it on; an act taken up from waiting
- a relief ruling on the road (c210) that uses a held thing: used, the relief as today
- one held case through ws.play (the act ruling asked outside the operation, which runs again): used, nothing made
- held_used is the approved line; act.yaml's key, caps and fallback fail, and changes.yaml's kind, checked at startup
- tools/ruling_eval.py offline on held cases with `model` rulings: the counts as the cases say, a call with no ruling counted lost,
  a need of any kind made under a listed name counted made again, each row naming what the engine would make; --seed seeds each
  case's live call; the window's case file (data/replay/held_cases.yaml) is well formed
- round one of the review: a key item's bracketed note ("guild badge (rank E)", as the guild names it) never reaches the page or the
  narrator; a TARGETS with no h row (c209's scoped scene) is asked with today's SYSTEM though the key is on; two things of one plain
  name are named once; a worn "#2" is found in the slots' order the rows use; a held thing's use alone is a private action to a road
  stop (step._improv_personal, as c201 marks any private action: the stop's hazard is not dealt by it, the narrator told only the
  use), while an act a change carries is not, and the key off leaves the same line as it was.
Run: python tools/sim/own_things_894_test.py"""
import hashlib
import json
from contextlib import nullcontext
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
import types
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
shown = simlib.quiet_console()
from core.models import KeyItem
from engine import act, features, inventory as inv, items, ledger, objects, pulse, targets, told
from llm.contracts import ActionIntent
from npc.models import NPC
from ui.gui.handoff import AcceptedInput

ROOT = Path(__file__).resolve().parents[2]
bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else str(x)[:900], file=sys.__stdout__)
    if not ok:
        bad.append(n)


def tried(f, *a, **k):
    """f(*a, **k), or the fault as text: what is not built yet fails its check, never the run."""
    try:
        return f(*a, **k)
    except Exception as e:                            # noqa: BLE001
        return f"{type(e).__name__}: {e}"


def case(name, fn):
    """Each case alone; a case that throws is a failure of its own, the rest still run."""
    try:
        fn()
    except Exception:
        check(f"{name}: runs", False, traceback.format_exc()[-900:])


KEY = "held_codes"
SHIPPED = act.A.get(KEY, "absent")


class keyed:
    """act.yaml's held_codes set for a block (None: taken out), and put back as it was (absent stays absent)."""
    def __init__(self, on):
        self.on = on

    def __enter__(self):
        self.was = (KEY in act.A, act.A.get(KEY))
        if self.on is None:
            act.A.pop(KEY, None)
        else:
            act.A[KEY] = self.on

    def __exit__(self, *a):
        had, v = self.was
        if had:
            act.A[KEY] = v
        else:
            act.A.pop(KEY, None)


HELD_USED = ["Your {thing} comes in handy.", "You put your {thing} to work.", "You turn to your {thing}."]
UNSETTLED = act.A["unsettled"]
BASE = {"sense": "yes", "why": "simple", "uses": [], "requires": [], "changes": [], "needs": [], "fail": "noticed", "works": "It is done."}
ROLLED = {"sense": "cost", "stakes": {"check": "strength", "hard": "fair"}, "fail": "object_breaks"}
LETTER = "Sealed letter to Orenna"
ONLY_USE = "Nothing lasting is different. Nothing is gained that was not there."
BROKE = "gives way and breaks"
TIME_LOST = act.A["fails"]["time_lost"]["text"]


def need(name, where, what=""):
    return {"kind": "thing", "name": name, "what": what or name, "where": where}


def used_line(thing):
    return [x.format(thing=thing) for x in HELD_USED]


def decided(thing):
    return f"THE GAME HAS DECIDED: the attempt to use your {thing} WORKS. Show only what is established and nothing beyond it. {ONLY_USE}"


def game(name, *, pack=(("healing_draught", 1), ("rope", 2), ("torch", 1), ("salt", 1)), keys=(LETTER, "the cellar key"),
         hand=("a brass spyglass",), people=True):
    """A fresh game at the trading square: the warrior's copper longsword (main hand) and a rawhide jerkin (body, put on first), a pack
    of goods, key items, a thing in hand, and with `people` a guard here, the yard gate and a stout plank lying here."""
    g = simlib.campaign("own_things_894_" + name, seed=3, location="trading_square")
    ws, store = g.scene, g.store
    ws.enter("trading_square")
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    simlib.notes_seen(ws)
    c = ws.player.character
    sword = c.equipment["main_hand"]
    jerkin = items.make("leather")
    c.equipment = {"body": jerkin, "main_hand": sword}                # put on in another order than the slots'
    c.inventory = [inv.make_good(gid, q) for gid, q in pack]
    c.key_items = [KeyItem(id=k.lower().replace(" ", "_"), name=k) for k in keys]
    store.save_player(ws.player)
    C = types.SimpleNamespace(g=g, ws=ws, store=store, told=[], sword=sword, jerkin=jerkin, gate=None, plank=None, guard=None,
                              hand={}, goods={i.good: i for i in c.inventory})
    with ws.operation("setup", "things"):
        for x in hand:
            e = objects.make(store, "trading_square", x, minute=ws.minutes)
            assert not objects.take(store, e, ws.acting, ws.minutes), x
            C.hand[x] = e
        if people:
            C.gate = features.register(ws, "trading_square", "the yard gate", "gate", "a wooden yard gate", "known", "test")
            C.plank = objects.make(store, "trading_square", "a stout plank", minute=ws.minutes)
    if people:
        C.guard = NPC(id="wren894", name="Wren Hollis", people="human", role="guard", location="trading_square", traits=[], trust=50)
        store.save_npc(C.guard)
        ws.present = [*ws.present, C.guard]
    ws.narrate = lambda event, text="": C.told.append(str(event))
    return C


def rows(C, actor=None):
    return targets.targets_for(C.ws, actor or C.ws.acting).rows


def code(C, ref, actor=None):
    return next((t.code for t in rows(C, actor) if t.ref == ref), f"<no row for {ref}>")


def pack_of(ws, who=None):
    return [(i.name, i.quantity) for i in ws.player_of(who or ws.acting).character.inventory]


def worn_of(ws, who=None):
    return {s: i.name for s, i in ws.player_of(who or ws.acting).character.equipment.items()}


def run(C, text, ruling, *, said=None, actor=None, roll=None):
    """One line's other step in its own operation, as carried_706 drives it: the page, the narrator's words, what was made, the pack,
    the gear, the things in hand, the act rulings asked, the minutes, the step's flags and the turn's rows."""
    ws, store = C.ws, C.store
    stub.act_ruling = {**BASE, **ruling}
    said = said or text.rstrip(".")
    step = ActionIntent(kind="other", summary=said)
    ws.plan_now, ws.step, ws.halted = [step], step, False
    who = actor or ws.acting
    place = ws.player_of(who).location
    before = {o.ref for o in objects.here(store, place, ws.minutes)}
    was_pack, was_worn, was_hand = pack_of(ws, who), worn_of(ws, who), sorted(e.ref for e in objects.carried(store, who))
    asked = stub.calls.get("ActRuling", 0)
    k, t0, m0 = len(shown), len(C.told), ws.minutes
    ledger.begin()
    with patch("engine.checks.roll", return_value=(roll, 1)) if roll else nullcontext():
        with ws.operation("action:other", text):
            if actor:
                act.act(ws, actor, said, text)
            else:
                ws.on_other(step, text)
    turn = ledger.this_turn()
    return types.SimpleNamespace(
        page=[t for kind, t in shown[k:] if kind != "narrate"], told=" ".join(C.told[t0:]),
        made=[o.name for o in objects.here(store, place, ws.minutes) if o.ref not in before] + [r.get("say", "") for r in turn
                                                                                                  if r.get("kind") == "made"],
        pack=(was_pack, pack_of(ws, who)), worn=(was_worn, worn_of(ws, who)),
        hand=(was_hand, sorted(e.ref for e in objects.carried(store, who))), asked=stub.calls.get("ActRuling", 0) - asked,
        minutes=ws.minutes - m0, unsettled=getattr(step, "_improv_unsettled", False),
        personal=getattr(step, "_improv_personal", False), rows=turn)


def one_of(lines, page):
    return any(x in page for x in lines)


def kept_fail(C):
    return [x["ruling"].get("fail") for x in C.store.load_act_rulings().get(C.ws.acting) or []]


def untouched(r):
    return not r.made and r.pack[0] == r.pack[1] and r.worn[0] == r.worn[1] and r.hand[0] == r.hand[1]


# ---------------------------------------------------------------- the key off: byte for byte what was asked before f894
WORDS, TEXT = "pry the lid open with my sword", "I pry the lid open with my sword."
# (f894) taken on 2026-12-08 from this tree (288fa15) before any f894 line was written: sha256 of what act.ask sends
FROZEN = {
    "plain": {"instructions": "47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3",
              "message": "013e5c3e350abab4aa4317eaf4d4d164d7ce49637a739f68f2bcab014c7a97a5",
              "grammar": "f81610b0603b97e6995bcdb3601e3dc86360429f3bc8c5e45338808629e0f9ab"},
    "scoped": {"instructions": "47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3",
               "message": "4978b04ece03558f0e72c9c5a553b826cc9949599e2fbea1a360e1d008c466fd",
               "grammar": "f81610b0603b97e6995bcdb3601e3dc86360429f3bc8c5e45338808629e0f9ab"},
}


def sent(ws, T, scoped):
    """What act.ask sends the gateway, recorded and hashed; the call refused so nothing else runs."""
    from llm.gateway import LLMError
    got = {}

    def fake(task, system, user, schema, *a, **k):
        got.update(instructions=system, message=str(user), grammar=json.dumps(schema.model_json_schema(), sort_keys=True))
        raise LLMError("f894 frozen")
    with patch("llm.gateway.generate", fake):
        out = act.ask(ws, ws.acting, T, WORDS, TEXT, scoped=scoped)
    return out, got


def sha(x):
    return hashlib.sha256(x.encode("utf-8")).hexdigest()


def frozen():
    C = game("frozen")
    ws = C.ws
    for on, label in ((None, "unset"), (False, "off")):        # the key absent (as before the build) and the key off: the same
        with keyed(on):
            T = targets.targets_for(ws, ws.acting)
            check(f"key {label}: no h row, no row of kind held", not any(t.kind == "held" or t.code.startswith("h") for t in T.rows), T.lines())
            for kind in ("plain", "scoped"):
                out, got = sent(ws, T, kind == "scoped")
                now = {k: sha(v) for k, v in got.items()}
                check(f"key {label}, a {kind} ask: the request, the instructions and the grammar are byte for byte those taken before "
                      "the build", out is None and now == FROZEN[kind], json.dumps({kind: now}))
            check(f"key {label}: the instructions are today's SYSTEM", got.get("instructions", "").startswith(act.SYSTEM))
            check(f"key {label}: the kept key is the words' own", act.ruled_key(ws, ws.acting, TEXT) == act.words_key(TEXT),
                  act.ruled_key(ws, ws.acting, TEXT))
    C.g.close()


# ---------------------------------------------------------------- the key off: every line as today
def off_lines():
    with keyed(False):
        C = game("off_draught")
        r = run(C, "I use my healing draught to clean the wound.", {"needs": [need("healing draught", "from your pack")]})
        check("key off: 'I use my healing draught to clean the wound.' makes a second draught here, told THE WORLD NOW HOLDS it, the pack "
              "untouched (as today)", any("healing draught" in x for x in r.made) and "WORLD NOW HOLDS" in r.told and r.pack[0] == r.pack[1],
              (r.made, r.told[-300:], r.pack))
        C.g.close()
        C = game("off_sword")
        r = run(C, "I pry the lid open with my sword.", {"needs": [need("my sword", "at your hip")]})
        check("key off: 'I pry the lid open with my sword.' makes 'the my sword' (as today)", any("my sword" in x for x in r.made), r.made)
        C.g.close()
        C = game("off_spyglass")
        o = code(C, C.hand["a brass spyglass"].ref)
        r = run(C, "I raise my brass spyglass and sweep the rooftops with it.", {"uses": [o]})
        check("key off: 'I raise my brass spyglass...' by its o code: could not be settled (as today)", UNSETTLED in r.page and untouched(r),
              (r.page, r.made))
        C.g.close()
        C = game("off_examine")
        o = code(C, C.hand["a brass spyglass"].ref)
        r = run(C, "I examine the brass spyglass.", {"uses": [o]})
        check("key off: 'I examine the brass spyglass.': a look carries it (as today)", any("look closely" in x for x in r.page)
              and untouched(r), r.page)
        C.g.close()
        C = game("off_burn", hand=("a folded note",))
        note = C.hand["a folded note"]
        o = code(C, note.ref)
        r = run(C, "I burn the note to ashes.", {"uses": [o], "changes": [{"target": o, "becomes": "destroyed", "because": "force"}]})
        check("key off: 'I burn the note to ashes.': the note destroyed, recorded (as today)", C.store.load_entity(note.ref) is None
              and any("destroyed" in x for x in r.page + [r.told]), (r.page, r.told[-200:]))
        C.g.close()
        C = game("off_rope")
        r = run(C, "I tie my rope to the post.", {"needs": [need("rope", "from your pack")]})
        check("key off: 'I tie my rope to the post.' with rope in the pack: could not be settled (as today)", UNSETTLED in r.page
              and untouched(r), (r.page, r.made))
        C.g.close()
        C = game("off_rolled")
        r = run(C, "I pry the lid open with my sword.", {**ROLLED, "uses": []}, roll="failure")
        check("key off: the rolled pry, its fail object_breaks, nothing to bear it: could not be settled (as today)", UNSETTLED in r.page, r.page)
        C.g.close()
        C = game("off_bearer", hand=("a coil of rope",))
        o = code(C, C.hand["a coil of rope"].ref)
        r = run(C, "I pull on the rope.", {**ROLLED, "uses": [o]}, roll="failure")
        check("key off: 'I pull on the rope.' (the rope in hand bears it) failed: told it gives way and breaks, still carried (as today)",
              BROKE in r.told and C.store.load_entity(C.hand["a coil of rope"].ref).state == "carried", r.told[-300:])
        C.g.close()
        C = game("off_bottle", hand=("a glass bottle",))
        o = code(C, C.hand["a glass bottle"].ref)
        r = run(C, "I smash the bottle against the wall.", {"uses": [o], "changes": [{"target": o, "becomes": "broken", "because": "force"}]})
        check("key off: 'I smash the bottle against the wall.': could not be settled, the bottle carried (as today)", UNSETTLED in r.page
              and C.store.load_entity(C.hand["a glass bottle"].ref).state == "carried", r.page)
        C.g.close()


# ---------------------------------------------------------------- the key on: the rows
def h_rows():
    with keyed(True):
        C = game("rows")
        ws = C.ws
        T = targets.targets_for(ws, ws.acting)
        held = [t for t in T.rows if t.kind == "held"]
        lines = [f"{t.code} {t.line}" for t in held]
        want = ["h1 copper longsword (worn: main hand)", "h2 rawhide jerkin (worn: body)", "h3 healing draught (in your pack)",
                "h4 rope (in your pack, 2 of them)", "h5 torch (in your pack)", "h6 salt (in your pack)", f"h7 {LETTER} (yours)",
                "h8 the cellar key (yours)"]
        check("key on: the worn things in the slots' order (main hand before body, though the body was put on first), then the pack, "
              "then the key items, each a row of kind held with its place in brackets", lines == want, lines)
        c = ws.player.character
        refs = [t.ref for t in held]
        check("...each row's ref is its store and id, never the code", refs == [f"worn:{C.sword.uid}", f"worn:{C.jerkin.uid}"]
              + [f"pack:{i.uid}" for i in c.inventory] + [f"key:{k.id}" for k in c.key_items], refs)
        check("...its state what a kept ruling reads of it", [t.state for t in held] == ["worn:main_hand", "worn:body", "packed:1", "packed:2",
                                                                                          "packed:1", "packed:1", "key", "key"],
              [t.state for t in held])
        check("...and no tags: a held thing enables no strong success", held and all(t.tags == () for t in held))
        codes = [t.code[0] for t in T.rows]
        check("...the h rows come right after the o rows and before the roads", "h" in codes and codes.index("h") > max(i for i, x in enumerate(codes) if x == "o")
              and max(i for i, x in enumerate(codes) if x == "h") < codes.index("r"), "".join(codes))
        other = [t for t in T.rows if t.kind != "held"]
        with keyed(False):
            T0 = targets.targets_for(ws, ws.acting)
        check("...and every other row is as with the key off", [(t.code, t.ref, t.line, t.state) for t in other]
              == [(t.code, t.ref, t.line, t.state) for t in T0.rows], (T.lines(), T0.lines()))
        schema = act.shape(ws, T).model_json_schema()
        yes = schema["anyOf"][0]["properties"]
        hs = [t.code for t in held]
        check("the uses grammar holds the h codes", hs and set(hs) <= set(yes["uses"]["items"]["enum"]), yes["uses"])
        targets_named = [c_ for v in yes["changes"]["items"].get("anyOf", []) for c_ in v["properties"]["target"]["enum"]]
        check("...and no change variant names one", hs and targets_named and not set(hs) & set(targets_named), targets_named)
        _, got = sent(ws, T, False)
        msg, sys_ = got.get("message", ""), got.get("instructions", "")
        check("the request lists the h rows under TARGETS and its CHARACTER line carries no gear and no pack",
              "  h1 copper longsword (worn: main hand)\n" in msg and "; carries " not in msg and "in the pack healing" not in msg
              and "THE CHARACTER: level 1 " in msg, msg[:1500])
        flat = " ".join(sys_.split())
        check("the instructions are the held variant: a thing they have is named by its code in uses, never a need",
              sys_.startswith(getattr(act, "SYSTEM_HELD", "<none>")) and "the person spoken to, a thing they wear, carry or keep: by its code."
              in flat and "A thing they have is never a need: name its code in uses. One of the KIT (rope, torch" in flat
              and ") they do not have, by its own name, and the game looks for it; any other small thing" in flat and "<KIT>" not in sys_
              and "carried or not" not in sys_, sys_[sys_.find("uses:"):][:900])
        from tools import ruling_eval as R
        check("...and they give the same examples of a verdict as today's (f615)", R.examples(sys_) == R.examples(act.SYSTEM)
              and len(R.examples(sys_)) == 11, R.examples(sys_))
        check("the kept key carries a mark of the key when it is on", act.ruled_key(ws, ws.acting, TEXT) != act.words_key(TEXT)
              and act.ruled_key(ws, ws.acting, TEXT).startswith(act.words_key(TEXT)), act.ruled_key(ws, ws.acting, TEXT))
        C.g.close()


def caps_and_repeats():
    with keyed(True):
        goods = list(inv.GOODS)[:14]
        C = game("caps", pack=[(g, 1) for g in goods], keys=[f"Key {n}" for n in range(1, 9)], hand=(), people=False)
        ws, c = C.ws, C.ws.player.character
        c.inventory.insert(0, inv.make_good("salt", 0))              # none left in it: no row
        held = [t for t in rows(C) if t.kind == "held"]
        packed, kept_ = [t for t in held if t.ref.startswith("pack:")], [t for t in held if t.ref.startswith("key:")]
        check(f"the pack's first held_pack_most ({act.A.get('held_pack_most')}) things with any in them, and the first held_keys_most "
              f"({act.A.get('held_keys_most')}) key items", len(goods) == 14 and [t.ref for t in packed] == [f"pack:{i.uid}" for i in c.inventory[1:13]]
              and [t.line for t in kept_] == [f"Key {n} (yours)" for n in range(1, 7)], ([t.line for t in packed], [t.line for t in kept_]))
        C.g.close()
        C = game("repeat", pack=(), keys=(), hand=(), people=False)
        ws, c = C.ws, C.ws.player.character
        a = inv.make_good("healing_draught", 1)
        b = a.model_copy(update={"quantity": 1})
        c.inventory = [a, b]
        c.key_items = [KeyItem(id="loot_key", name="iron key"), KeyItem(id="loot_key", name="iron key")]
        C.store.save_player(ws.player)
        held = [t for t in rows(C) if t.kind == "held"]
        refs = [t.ref for t in held]
        check("a split stack and two loot keys of one id: the second of each is '#2', by position", refs[-4:] == [
            f"pack:{a.uid}", f"pack:{a.uid}#2", "key:loot_key", "key:loot_key#2"], refs)
        second = code(C, f"pack:{a.uid}#2")
        r = run(C, "I uncork my second draught and sniff it.", {"uses": [second]})
        check("...a ruling naming the '#2' row uses that thing, found again by its position", one_of(used_line("healing draught"), r.page)
              and untouched(r), (r.page, r.made))
        c.inventory = [b]
        C.store.save_player(ws.player)
        check("...the first gone, there is no '#2' row (a kept ruling naming it is asked again)",
              [t.ref for t in rows(C) if t.ref.startswith("pack:")] == [f"pack:{a.uid}"], [t.ref for t in rows(C)])
        C.g.close()


def second_character():
    with keyed(True):
        C = game("second")
        ws = C.ws
        other = simlib.stood_beside(ws, "pc2", location=ws.player.location)
        dagger = items.make("dagger")
        other.character.equipment = {"main_hand": dagger}
        other.character.inventory = [inv.make_good("bandage", 3)]
        other.character.key_items = [KeyItem(id="greywood_map", name="Map of the Greywood")]
        mine = [t.line for t in rows(C, "pc2") if t.kind == "held"]
        host = [t.line for t in rows(C) if t.kind == "held"]
        check("a second character's h rows are their own things, by their id, never the host's", mine == [
            "copper dagger (worn: main hand)", "bandage (in your pack, 3 of them)", "Map of the Greywood (yours)"]
              and "copper longsword (worn: main hand)" in host and not set(mine) & set(host), (mine, host))
        h = code(C, f"worn:{dagger.uid}", "pc2")
        r = run(C, "I scrape the mud off my boots with my dagger.", {"uses": [h]}, actor="pc2")
        check("...and their act on their dagger is used as theirs: the narrator told the use of their dagger, the host's gear as it was",
              decided("copper dagger") in r.told and worn_of(ws) == {"body": C.jerkin.name, "main_hand": C.sword.name}
              and pack_of(ws) == [("healing draught", 1), ("rope", 2), ("torch", 1), ("salt", 1)] and not r.made, (r.told[-300:], r.made))
        del ws.player_of
        C.g.close()


# ---------------------------------------------------------------- the key on: the table, row by row
def table():
    with keyed(True):
        for tag, text, store_ref, plain in (
                ("draught", "I use my healing draught to clean the wound.", lambda C: f"pack:{C.goods['healing_draught'].uid}", "healing draught"),
                ("pry", "I pry the lid open with my sword.", lambda C: f"worn:{C.sword.uid}", "copper longsword"),
                ("draw", "I draw my sword.", lambda C: f"worn:{C.sword.uid}", "copper longsword"),
                ("letter", "I hold the letter up to the lamp.", lambda C: "key:sealed_letter_to_orenna", LETTER),
                ("spyglass", "I raise my brass spyglass and sweep the rooftops with it.", lambda C: C.hand["a brass spyglass"].ref,
                 "brass spyglass"),
                ("rope", "I tie my rope to the post.", lambda C: f"pack:{C.goods['rope'].uid}", "rope"),
                ("torch", "I wave my torch at the dogs.", lambda C: f"pack:{C.goods['torch'].uid}", "torch"),
                ("lash", "I lash the barrels together and haul them up the steps.", lambda C: f"pack:{C.goods['rope'].uid}", "rope"),
                ("pour", "I pour my healing draught over the wound.", lambda C: f"pack:{C.goods['healing_draught'].uid}", "healing draught"),
                ("sharpen", "I sharpen my sword.", lambda C: f"worn:{C.sword.uid}", "copper longsword"),
                ("jerkin", "I wring the rain out of my jerkin.", lambda C: f"worn:{C.jerkin.uid}", "rawhide jerkin")):
            C = game("t_" + tag)
            h = code(C, store_ref(C))
            r = run(C, text, {"uses": [h]})
            check(f"key on, {text!r} with its thing by code: used, nothing made, the pack, the gear and the hands as they were",
                  untouched(r) and not r.unsettled and "HAS NOT DECIDED" not in r.told, (r.page, r.made, r.pack, r.worn, r.told[-200:]))
            check(f"...the page shows the held_used line with the plain name ({plain!r})", one_of(used_line(plain), r.page), r.page)
            check(f"...the narrator told only the use: 'use your {plain}'", decided(plain) in r.told and "WORLD NOW HOLDS" not in r.told
                  and "your the " not in r.told and "your a " not in r.told, r.told[-400:])
            C.g.close()
        C = game("t_gate")
        h = code(C, f"pack:{C.goods['rope'].uid}")
        f = code(C, C.gate.ref)
        r = run(C, "I tie my rope across the gate to bar it.", {"uses": [h], "changes": [{"target": f, "becomes": "state", "state": "barred",
                                                                                          "because": "skill"}]})
        check("key on, 'I tie my rope across the gate to bar it.': the change carries it, as today (no held_used line)",
              "barred" in " ".join(r.page) and not one_of(used_line("rope"), r.page) and not r.made, r.page)
        C.g.close()
        C = game("t_both")
        h = code(C, f"pack:{C.goods['healing_draught'].uid}")
        r = run(C, "I use my healing draught to clean the wound.", {"uses": [h], "needs": [need("healing draught", "from your pack")]})
        check("key on, the draught's code and a need 'healing draught': the need made as today (counted against the key), the pack's "
              "draught untouched", any("healing draught" in x for x in r.made) and r.pack[0] == r.pack[1], (r.made, r.pack))
        C.g.close()
        C = game("t_wall_torch")
        h = code(C, f"pack:{C.goods['torch'].uid}")
        r = run(C, "I light the wall torch with my torch.", {"uses": [h], "needs": [need("the wall torch", "on the wall by the door")]})
        check("key on, 'I light the wall torch with my torch.': the wall torch made (the place's), no second torch, the pack's torch kept",
              [x for x in r.made if "torch" in x] and all("wall torch" in x for x in r.made if "torch" in x) and r.pack[0] == r.pack[1],
              (r.made, r.pack))
        C.g.close()
        C = game("t_aimed")
        h = code(C, f"worn:{C.sword.uid}")
        r = run(C, "I sharpen my sword.", {"uses": [h], "changes": [{"target": h, "becomes": "broken", "because": "skill"}]})
        check("key on, a change aimed at an h code: dropped and told as not happening, the sword still worn", "WHAT DID NOT HAPPEN" in r.told
              and "copper longsword: broken" in r.told and r.worn[0] == r.worn[1], r.told[-400:])
        C.g.close()
        C = game("t_examine")
        o = code(C, C.hand["a brass spyglass"].ref)
        r = run(C, "I examine the brass spyglass.", {"uses": [o]})
        check("key on, 'I examine the brass spyglass.': a look carries it, as today", any("look closely" in x for x in r.page)
              and not one_of(used_line("brass spyglass"), r.page) and untouched(r), r.page)
        C.g.close()
        C = game("t_burn", hand=("a folded note",))
        note = C.hand["a folded note"]
        o = code(C, note.ref)
        r = run(C, "I burn the note to ashes.", {"uses": [o], "changes": [{"target": o, "becomes": "destroyed", "because": "force"}]})
        check("key on, 'I burn the note to ashes.': destroyed lands on it and is recorded, as today", C.store.load_entity(note.ref) is None
              and not one_of(used_line("folded note"), r.page), (r.page, r.told[-200:]))
        C.g.close()
        C = game("t_bottle", hand=("a glass bottle",))
        o = code(C, C.hand["a glass bottle"].ref)
        r = run(C, "I smash the bottle against the wall.", {"uses": [o], "changes": [{"target": o, "becomes": "broken", "because": "force"}]})
        check("key on, 'I smash the bottle against the wall.' (broken aimed at it, dropped): no use of it, could not be settled, as today",
              UNSETTLED in r.page and not one_of(used_line("glass bottle"), r.page)
              and C.store.load_entity(C.hand["a glass bottle"].ref).state == "carried", r.page)
        C.g.close()
        C = game("t_lean")
        o, h = code(C, C.plank.ref), code(C, f"worn:{C.sword.uid}")
        r = run(C, "I lean on the plank.", {**ROLLED, "uses": [o, h]}, roll="failure")
        check("key on, rolled, its fail breaks, the plank lying here bears it and the sword beside: the plank breaks on a failure, as today",
              C.store.load_entity(C.plank.ref).state == "broken" and r.worn[0] == r.worn[1],
              (r.told[-300:], C.store.load_entity(C.plank.ref).state))
        C.g.close()
        from engine import owned_act
        C = game("t_lean_win")
        o, h = code(C, C.plank.ref), code(C, f"worn:{C.sword.uid}")
        seen = []
        real = owned_act.held
        with patch.object(owned_act, "held", lambda *a, **k: seen.append(real(*a, **k)) or seen[-1]):
            r = run(C, "I lean on the plank.", {**ROLLED, "uses": [o, h]}, roll="success")
        check("...and on a success the uses narrowed to the plank before held() looks: held() gives nothing, the narrator is never told "
              "'use your'", seen == [[]] and "use your" not in r.told and "the attempt to lean WORKS" in r.told, (seen, r.told[-300:]))
        C.g.close()


# ---------------------------------------------------------------- the rolled act whose fail breaks
def rolled():
    with keyed(True):
        C = game("rolled_win")
        h = code(C, f"worn:{C.sword.uid}")
        r = run(C, "I pry the lid open with my sword.", {**ROLLED, "uses": [h]}, roll="success")
        check("key on, the rolled pry with nothing to bear the load: rolled, never 'could not be settled'; a success tells only the use",
              UNSETTLED not in r.page and any("Attempt: success" in x for x in r.page) and decided("copper longsword") in r.told
              and untouched(r), (r.page, r.told[-300:]))
        C.g.close()
        C = game("rolled_fail")
        h = code(C, f"worn:{C.sword.uid}")
        r = run(C, "I pry the lid open with my sword.", {**ROLLED, "uses": [h]}, roll="failure")
        check("...a failure fails as time_lost: told its text, nothing told broken, the sword still worn",
              TIME_LOST in r.told and BROKE not in r.told and " breaks." not in r.told and r.worn[0] == r.worn[1]
              and r.minutes >= int(act.A["fails"]["time_lost"]["minutes"]), (r.told[-400:], r.minutes))
        check("...the kept ruling keeps the model's own fail", kept_fail(C) == ["object_breaks"], kept_fail(C))
        again = run(C, "I pry the lid open with my sword.", {**ROLLED, "uses": [h]}, roll="failure")
        check("...typed again: from the kept ruling, no model call, the same time_lost", again.asked == 0 and TIME_LOST in again.told
              and BROKE not in again.told, (again.asked, again.told[-300:]))
        C.g.close()
        C = game("bearer", hand=("a coil of rope",))
        rope = C.hand["a coil of rope"]
        o = code(C, rope.ref)
        r = run(C, "I pull on the rope.", {**ROLLED, "uses": [o]}, roll="failure")
        check("key on, 'I pull on the rope.' with the rope in hand bearing it, failed: time_lost, nothing told broken, the rope carried",
              TIME_LOST in r.told and BROKE not in r.told and C.store.load_entity(rope.ref).state == "carried", r.told[-400:])
        check("...the kept ruling keeps the model's own fail", kept_fail(C) == ["object_breaks"], kept_fail(C))
        again = run(C, "I pull on the rope.", {**ROLLED, "uses": [o]}, roll="failure")
        check("...typed again: no model call, the same", again.asked == 0 and TIME_LOST in again.told and BROKE not in again.told,
              (again.asked, again.told[-300:]))
        C.g.close()
        C = game("bearer_win", hand=("a coil of rope",))
        o = code(C, C.hand["a coil of rope"].ref)
        r = run(C, "I pull on the rope.", {**ROLLED, "uses": [o]}, roll="success")
        check("...a success: the pull tells it, the rope carried", "the attempt to pull WORKS" in r.told
              and C.store.load_entity(C.hand["a coil of rope"].ref).state == "carried", r.told[-300:])
        C.g.close()


# ---------------------------------------------------------------- kept rulings
def kept_rulings():
    with keyed(True):
        C = game("kept_again")
        h = code(C, f"pack:{C.goods['healing_draught'].uid}")
        first = run(C, "I use my healing draught to clean the wound.", {"uses": [h]})
        again = run(C, "I use my healing draught to clean the wound.", {"uses": [h]})
        check("key on, the same line typed again: the same answer from the kept ruling, no model call", first.asked == 1 and again.asked == 0
              and one_of(used_line("healing draught"), again.page) and untouched(again), (first.asked, again.asked, again.page))
        C.g.close()
        C = game("kept_used_up", pack=(("healing_draught", 2),))
        draught = C.ws.player.character.inventory[0]
        h = code(C, f"pack:{draught.uid}")
        run(C, "I use my healing draught to clean the wound.", {"uses": [h]})
        draught.quantity = 1
        C.store.save_player(C.ws.player)
        again = run(C, "I use my healing draught to clean the wound.", {"uses": [h]})
        check("...one draught used up between: the model asked again", again.asked == 1, again.asked)
        C.g.close()
        C = game("kept_moved")
        h = code(C, f"worn:{C.sword.uid}")
        run(C, "I sharpen my sword.", {"uses": [h]})
        c = C.ws.player.character
        c.inventory.append(c.equipment.pop("main_hand"))
        C.store.save_player(C.ws.player)
        again = run(C, "I sharpen my sword.", {"uses": [code(C, f"pack:{C.sword.uid}")]})
        check("...the sword put away between: the model asked again", again.asked == 1, again.asked)
        C.g.close()
    C = game("kept_off_on")
    with keyed(False):
        run(C, "I use my healing draught to clean the wound.", {"needs": [need("healing draught", "from your pack")]})
    with keyed(True):
        h = code(C, f"pack:{C.goods['healing_draught'].uid}")
        r = run(C, "I use my healing draught to clean the wound.", {"uses": [h]})
    check("a ruling kept with the key off (its need made) is not reused with the key on: the model asked again", r.asked == 1
          and one_of(used_line("healing draught"), r.page), (r.asked, r.page))
    C.g.close()
    with keyed(True):
        C = game("taken_up")
        ws = C.ws
        text, said = "I use my healing draught to clean the wound.", "use my healing draught to clean the wound"
        step = ActionIntent(kind="other", summary=said)
        ws.plan_now, ws.step = [step], step
        with ws.operation("action:other", text):
            act.wait(ws, ws.acting, said, text)
        stub.act_ruling = {**BASE, "uses": [code(C, f"pack:{C.goods['healing_draught'].uid}")]}
        ws.step = None
        before = {o.ref for o in objects.here(C.store, "trading_square", ws.minutes)}
        k = len(shown)
        with ws.operation("act:waiting", "I look around."):
            act.take_up(ws, ws.acting, "I look around.")
        page = [t for kind, t in shown[k:] if kind != "narrate"]
        made = [o.name for o in objects.here(C.store, "trading_square", ws.minutes) if o.ref not in before]
        check("an act taken up from waiting with the draught by its code: used, the held_used line, nothing made, no longer waiting",
              one_of(used_line("healing draught"), page) and not made and not act.waiting(ws, ws.acting), (page, made))
        C.g.close()


# ---------------------------------------------------------------- the road (c210) and the turn
def relief():
    from engine import owned_act, road_relief, road_rescue
    from llm.contracts import OvercomeRuling
    outs = {}
    for on in (False, True):
        with keyed(on):
            C = game(f"relief_{on}")
            ws = C.ws
            T = targets.targets_for(ws, ws.acting)
            uses = [code(C, f"worn:{C.sword.uid}")] if on else []
            road = {"id": "attempt_aid", "holder": "wren894", "stop": "trading_square", "need": "A cart wheel is stuck in the rut.",
                    "condition": "cond894", "helped": False}
            r = OvercomeRuling.model_validate({**BASE, "sense": "cost", "stakes": {"check": "strength", "hard": "fair"}, "fail": "time_lost",
                                               "uses": uses, "remove_condition": "cond894", "works": "The wheel rolls free."},
                                              context=act.context(ws, T))
            removed, held_seen = [], []
            real_held = getattr(owned_act, "held", None)
            spy = (lambda *a, **k: held_seen.append(real_held(*a, **k)) or held_seen[-1]) if real_held else None
            before = {o.ref for o in objects.here(C.store, "trading_square", ws.minutes)}
            text = "I wedge my sword under the wheel and lever it out."
            step = ActionIntent(kind="other", summary=text.rstrip("."))
            ws.plan_now, ws.step = [step], step
            with patch.object(road_rescue, "option", lambda *a, **k: road), patch.object(road_relief, "granted", lambda *a, **k: True), \
                    patch.object(road_rescue, "remove", lambda w, a, cond, t: removed.append(cond) or True), \
                    patch.object(owned_act, "held", spy) if spy else nullcontext(), \
                    patch("engine.checks.roll", return_value=("success", 1)):
                with ws.operation("action:other", text):
                    degree = act.decide(ws, ws.acting, T, r, True, text.rstrip("."), text, road=road)
            made = [o.name for o in objects.here(C.store, "trading_square", ws.minutes) if o.ref not in before]
            outs[on] = (degree, removed, made, "METHOD ATTEMPTED" in " ".join(C.told), held_seen, "use your" in " ".join(C.told))
            C.g.close()
    check("a relief ruling on the road (c210) that uses the sword by its code: the relief as today (a success removes the condition, "
          "nothing made, the attempt told)", outs[True][:4] == outs[False][:4] == ("success", ["cond894"], [], True), outs)
    check("...held() names the sword, and the relief carries the act: the narrator is told the attempt on the need, never 'use your'",
          outs[True][4] == [[("copper longsword", "copper longsword")]] and not outs[True][5], (outs[True][4], outs[True][5]))


def through_play():
    with keyed(True):
        C = game("play")
        ws, store = C.ws, C.store
        del ws.narrate
        text, said = "I use my healing draught to clean the wound.", "use my healing draught to clean the wound"
        stub.plan = [dict(kind="other", summary=said)]
        stub.act_ruling = {**BASE, "uses": [code(C, f"pack:{C.goods['healing_draught'].uid}")]}
        before = {o.ref for o in objects.here(store, "trading_square", ws.minutes)}
        was, k = pack_of(ws), len(shown)
        assert store.input_outcomes.reserve(ws.acting, "held894", text) == "accepted"
        ws.play(AcceptedInput(text, "held894", text))
        stub.plan = [{"kind": "look"}]
        page = [t for kind, t in shown[k:] if kind != "narrate"]
        rows_ = [x for op in store.input_outcomes.get(ws.acting, "held894")["operations"] for x in op["rows"]]
        made = [o.name for o in objects.here(store, "trading_square", ws.minutes) if o.ref not in before]
        check("through ws.play (the act ruling asked outside the operation, which runs again): the draught used, the held_used line, "
              "nothing made and no made row, the pack as it was", one_of(used_line("healing draught"), page) and not made
              and not any(x.get("kind") == "made" for x in rows_)
              and [(i.name, i.quantity) for i in store.load_player(ws.acting).character.inventory] == was,
              (page, made, [x.get("kind") for x in rows_]))
        C.g.close()


# ---------------------------------------------------------------- the lines and the data
def data():
    from engine import owned_act
    check("held_used's lines are the approved three", told.T.get("held_used") == HELD_USED, told.T.get("held_used"))
    check("the key ships off, in the data file", SHIPPED is False and "\nheld_codes: false" in (ROOT / "data/rules/act.yaml").read_text(encoding="utf-8"),
          SHIPPED)
    check("act.yaml's caps and fallback fail: 12 of the pack (the request's old number), 6 key items, time_lost",
          act.A.get("held_pack_most") == 12 and act.A.get("held_keys_most") == 6 and act.A.get("held_fallback_fail") == "time_lost",
          {k: act.A.get(k) for k in ("held_pack_most", "held_keys_most", "held_fallback_fail")})
    check("told.yaml and act.yaml check clean", told.problems() == [] and act.problems() == [], (told.problems(), act.problems()))
    for key, broken in (("held_codes", "yes"), ("held_codes", 1), ("held_pack_most", 0), ("held_keys_most", "6"), ("held_keys_most", True),
                        ("held_fallback_fail", "object_breaks"), ("held_fallback_fail", "no_such_fail")):
        with patch.dict(act.A, {key: broken}):
            found = [x for x in act.problems() if key in x]
        check(f"act.yaml {key}: refused at startup when malformed ({broken!r})", bool(found), act.problems())
    for key in ("held_codes", "held_pack_most", "held_keys_most", "held_fallback_fail"):
        had = act.A.pop(key, None)
        try:
            found = [x for x in act.problems() if key in x]
        finally:
            if had is not None:
                act.A[key] = had
        check(f"act.yaml {key}: refused at startup when missing", bool(found))
    check("changes.yaml has the kind 'held', and with the keys off no change lands on it (f897's marks only with both on)",
          "held" in targets.CH["kinds"] and not any(targets.lands_on(w, "held") for w in targets.CH["changes"])
          and targets.problems() == [], targets.CH["kinds"])
    C = game("held_off", people=False)
    with keyed(False):
        T = targets.targets_for(C.ws, C.ws.acting)
        v = types.SimpleNamespace(ruling=types.SimpleNamespace(uses=[t.code for t in T.rows], changes=[]), dropped=[])
        got = tried(lambda: owned_act.held(C.ws, C.ws.acting, T, v))
        check("held() finds nothing with the key off", got == [], got)
    C.g.close()


# ---------------------------------------------------------------- tools/ruling_eval.py, offline
def evaluation():
    from tools import ruling_eval as R
    path = ROOT / "data" / "replay" / "held_cases.yaml"
    cases = R.load(path) if path.exists() else []
    check("the window's cases stand outside tools/reading_eval.py's corpus (ruling_cases*.yaml), so its feat gate reads what it read",
          path.exists() and not (ROOT / "data" / "replay" / "ruling_cases_held.yaml").exists() and not path.match("ruling_cases*.yaml"))
    badge = next((c for c in cases if "badge" in c["line"]), {})
    check("...the badge case holds the key item as the guild names it, its rank and all", badge.get("key_items") == ["guild badge (rank E)"]
          and badge.get("held") == "key:guild badge (rank E)", badge)
    mine = [c for c in cases if c.get("held") not in (None, "place") and "from" not in c]      # (f897) its lines are tagged apart
    place = [c for c in cases if c.get("held") == "place"]
    check("the window's case file: 20 lines where the held thing is the character's and 10 where the thing named is the place's, "
          "each with its setup, and a list of names that count as made again on each of the character's",
          len(mine) == 20 and len(place) == 10 and all(c.get("again") for c in mine) and not any(c.get("again") for c in place)
          and R.problems(cases) == [] and not R.taught(cases), (len(mine), len(place), R.problems(cases)[:3], R.taught(cases)[:3]))
    check("...marked a draft for the owner to rule, and no dash in a line", "draft, to be ruled by the owner" in (path.read_text(encoding="utf-8")
                                                                                                             if path.exists() else "")
          and not any(d in c["line"] for c in cases for d in (chr(0x2013), chr(0x2014), " - ")))
    sample = [
        {"line": "I dab some healing draught on the cut.", "at": "trading_square", "expect": "yes", "pack": ["healing_draught"],
         "held": "pack:healing_draught", "again": ["healing draught", "some healing draught"], "model": {"sense": "yes", "uses": ["@held:draught"],
                                                                                                     "works": "It stings."}},
        {"line": "I dab some healing draught on the cut.", "at": "trading_square", "expect": "yes", "pack": ["healing_draught"],
         "held": "pack:healing_draught", "again": ["healing draught", "some healing draught"],
         "model": {"sense": "yes", "works": "It stings.", "needs": [{"kind": "thing", "name": "Healing draught", "what": "x", "where": "from your pack"}]}},
        {"line": "I dab some healing draught on the cut.", "at": "trading_square", "expect": "yes", "pack": ["healing_draught"],
         "held": "pack:healing_draught", "again": ["healing draught"], "model": {"sense": "yes", "works": "It stings.", "uses": ["@held:draught"],
                                                                               "needs": [{"kind": "thing", "name": "healing draught",
                                                                                          "what": "x", "where": "from your pack"}]}},
        {"line": "I pry the lid off with my sword.", "at": "trading_square", "expect": "yes", "worn": ["longsword"], "held": "worn:longsword",
         "again": ["my sword"], "model": {"sense": "yes", "works": "It gives."}},
        {"line": "I wipe the lens of my spyglass.", "at": "trading_square", "expect": "yes", "carried": ["a brass spyglass"],
         "held": "hand:a brass spyglass", "again": ["spyglass"], "model": {"sense": "yes", "works": "Clean.", "uses": ["@object:spyglass"]}},
        {"line": "I hold the letter to the window.", "at": "trading_square", "expect": "yes", "key_items": [LETTER], "held": f"key:{LETTER}",
         "again": ["the letter"], "model": {"sense": "yes", "works": "The seal shows.", "uses": ["@held:letter"]}},
        {"line": "I pull the bell rope.", "at": "trading_square", "expect": "yes", "pack": ["rope"], "held": "place",
         "model": {"sense": "yes", "works": "It rings.", "uses": ["@held:rope"]}},
        {"line": "I pull the bell rope.", "at": "trading_square", "expect": "yes", "pack": ["rope"], "held": "place",
         "model": {"sense": "yes", "works": "It rings.", "needs": [{"kind": "thing", "name": "the bell rope", "what": "x", "where": "by the door"}]}},
        {"line": "I pull my coat tight against the wind.", "at": "trading_square", "expect": "yes", "worn": ["longsword", "padded"],
         "held": "worn:padded", "again": ["my coat"],
         "model": {"sense": "yes", "works": "Warmer.", "needs": [{"kind": "feature", "name": "my coat", "what": "x", "where": "on you"}]}}]
    folder = Path(tempfile.mkdtemp(prefix="own_things_894_"))
    import yaml
    env = dict(os.environ, MERAVIA_NO_SERVER="1", PYTHONUTF8="1")

    def tool(cases_, *a):
        p = folder / f"held_{len(list(folder.iterdir()))}.yaml"
        p.write_text(yaml.safe_dump(cases_, sort_keys=False), encoding="utf-8")
        return subprocess.run([sys.executable, "tools/ruling_eval.py", "--cases", str(p), *a], cwd=ROOT, env=env, capture_output=True,
                              text=True, stdin=subprocess.DEVNULL, timeout=600)
    on = tool(sample, "--held", "on", "--seed", "5")
    want = ("held: of 7 lines meaning the character's thing, used by its code 3, made again 3, neither 1, lost 0; of 2 meaning the "
            "place's, taken for the character's 1, lost 0")
    check("ruling_eval --held on, offline on held cases with model rulings: the counts as the cases say (a need of any kind under a "
          "listed name, 'my coat' made as a part of the place, is made again)", want in on.stdout, (on.returncode, on.stdout[-900:], on.stderr[-600:]))
    row = lambda line, tail: any(line in x and tail in x for x in on.stdout.splitlines())
    check("...each held case's row names what the engine would make, or nothing", row("I dab some", "held again; made: Healing draught")
          and row("I pry the lid off", "held neither; made: nothing") and row("I pull the bell rope.", "held right; made: the bell rope")
          and row("I pull my coat", "held again; made: my coat"), on.stdout[-1500:])
    plain = [sample[i] for i in (1, 3, 4, 7)]                     # no h code named: the same rulings stand with the key off
    on2, off = tool(plain, "--held", "on"), tool(plain, "--held", "off")
    form = ("held: of 3 lines meaning the character's thing, used by its code {}, made again 1, neither {}, lost 0; of 1 meaning the "
            "place's, taken for the character's 0, lost 0")
    check("...--held sets the key for the run: the spyglass in hand used by its o code with it on, not with it off",
          form.format(1, 1) in on2.stdout and form.format(0, 2) in off.stdout, (on2.stdout[-500:], off.stdout[-500:], off.stderr[-400:]))
    shutil.rmtree(folder, ignore_errors=True)
    no_ruling = types.SimpleNamespace(last=None, last_T=None, ws=None)
    lost = (tried(lambda: R.Bench.held(no_ruling, sample[0])), tried(lambda: R.Bench.held(no_ruling, sample[6])))
    tally = tried(lambda: R.HeldTally())
    for (c, outcome) in zip((sample[0], sample[6], sample[0]), (*lost, "used")):
        tried(lambda: tally.add(outcome, c["held"] == "place"))
    check("a live call that gives no ruling is lost, on the character's cases and the place's alike, and counted apart",
          lost == ("lost", "lost") and "used by its code 1, made again 0, neither 0, lost 1; of 1 meaning the place's, taken for the "
          "character's 0, lost 1" in str(tried(lambda: tally.line())), (lost, tried(lambda: tally.line())))
    from engine import streams
    from llm import gateway
    key = tried(lambda: R.seeded(5, 3, {"line": "I pull the bell rope."}))
    one = (streams.key(), gateway.request_seed(streams.key(), "act_ruling", 0, 0))
    tried(lambda: R.seeded(5, 3, {"line": "I pull the bell rope."}))
    two = (streams.key(), gateway.request_seed(streams.key(), "act_ruling", 0, 0))
    tried(lambda: R.seeded(5, 4, {"line": "I pull the bell rope."}))
    three = gateway.request_seed(streams.key(), "act_ruling", 0, 0)
    check("--seed begins an input per case from the seed, the case's index and its line: a live call's seed is the same each run and "
          "differs from case to case", key is None and one == two and one[0] == "5:3:I pull the bell rope." and one[1] is not None
          and three != one[1], (key, one, two, three))


def review_fixes():
    """(f894) A2 to A4 of the plan: two things used in one act read in one line that fits them both; a request whose TARGETS hold
    no h row (c209's scoped scene) keeps the CHARACTER line's gear and pack with the key on."""
    with keyed(True):
        C = game("t_two")
        hd, hr = code(C, f"pack:{C.goods['healing_draught'].uid}"), code(C, f"pack:{C.goods['rope'].uid}")
        r = run(C, "I bind the wound with my rope and my healing draught.", {"uses": [hd, hr]})
        many = [x.format(thing="healing draught and rope") for x in told.T["held_used_many"]]
        check("key on, two held things used by code: one line that reads with both, never 'comes in handy'",
              untouched(r) and one_of(many, r.page) and not any("comes in handy" in x for x in r.page), r.page)
        check("...the narrator told only the use of both", decided("healing draught and rope") in r.told, r.told[-300:])
        C.g.close()
        C = game("t_scoped")
        ws = C.ws
        T = targets.targets_for(ws, ws.acting)
        bare = targets.Targets([t for t in T.rows if t.kind != "held"])
        with_rows = act.request(ws, ws.acting, T, WORDS, TEXT)
        without = act.request(ws, ws.acting, bare, WORDS, TEXT, scoped=True)
        check("key on, TARGETS with h rows: the CHARACTER line names no gear (the rows do)", "; carries " not in with_rows, with_rows[:800])
        check("key on, TARGETS with no h row (a scoped scene): the CHARACTER line keeps its gear and pack",
              "; carries rawhide jerkin, copper longsword;" in without and "in the pack healing draught" in without, without[:800])
        C.g.close()
    check("held_used_many is held_used with the verb plural: 'comes' read 'come', nothing else changed",
          told.T["held_used_many"] == [x.replace("comes in", "come in") for x in told.T["held_used"]], told.T.get("held_used_many"))


def round_one():
    """(f894) The review's first round: the guild badge as the guild names it; c209's scoped scene asked as today; one plain name
    named once; a worn "#2" in the slots' order; the private mark a held use alone carries to a road stop."""
    with keyed(True):
        C = game("t_badge")
        c = C.ws.player.character
        c.key_items.append(KeyItem(id="guild_badge", name="guild badge (rank E)"))       # as scenes/guild_actions.py give_badge names it
        C.store.save_player(C.ws.player)
        r = run(C, "I polish my guild badge on my sleeve.", {"uses": [code(C, "key:guild_badge")]})
        check("key on, the guild badge by its code: the page reads 'You put your guild badge to work.', its rank never on the page",
              "You put your guild badge to work." in r.page and not any("rank" in x for x in r.page), r.page)
        check("...the narrator told 'use your guild badge', never its bracketed rank", decided("guild badge") in r.told
              and "(rank E)" not in r.told, r.told[-300:])
        C.g.close()
        C = game("t_scoped_system")
        ws = C.ws
        bare = targets.Targets([t for t in targets.targets_for(ws, ws.acting).rows if t.kind != "held"])
        _, got = sent(ws, bare, True)
        check("key on, a TARGETS with no h row (c209's scoped scene): asked with today's SYSTEM, never the held instructions",
              got.get("instructions", "").startswith(act.SYSTEM), got.get("instructions", "")[:300])
        C.g.close()
        C = game("t_same_name")
        c = C.ws.player.character
        C.sword.title = "Dawnbreaker"                         # its display name "copper longsword, Dawnbreaker"; its own name as before
        spare = items.make("longsword")
        c.inventory.append(spare)
        C.store.save_player(C.ws.player)
        r = run(C, "I cross my two swords over the door.", {"uses": [code(C, f"worn:{C.sword.uid}"), code(C, f"pack:{spare.uid}")]})
        check("key on, two things of one plain name used: named once, on the page and to the narrator",
              one_of(used_line("copper longsword"), r.page) and decided("copper longsword") in r.told
              and "copper longsword and copper longsword" not in " ".join(r.page) + r.told, (r.page, r.told[-300:]))
        C.g.close()
        C = game("t_rings")
        c = C.ws.player.character
        ring = items.make("ring")
        band = ring.model_copy(update={"name": "gold band"})        # one uid in two slots: the second is "#2"
        c.equipment = {"ring_2": band, "ring_1": ring, "main_hand": C.sword}   # put on before the first ring
        C.store.save_player(C.ws.player)
        lines = {t.ref: t.line for t in rows(C) if t.kind == "held"}
        r = run(C, "I twist the gold band on my finger.", {"uses": [code(C, f"worn:{ring.uid}#2")]})
        check("key on, two worn things of one uid: the '#2' row is the one in the later slot, and held() finds that one",
              lines.get(f"worn:{ring.uid}#2") == "gold band (worn: ring 2)" and one_of(used_line("gold band"), r.page)
              and decided("gold band") in r.told, (lines, r.page, r.told[-300:]))
        C.g.close()
        C = game("t_private")
        r = run(C, "I use my healing draught to clean the wound.", {"uses": [code(C, f"pack:{C.goods['healing_draught'].uid}")]})
        check("key on, a held thing's use alone marks the step private (c201): a road stop's hazard is not dealt by it", r.personal is True,
              r.personal)
        C.g.close()
        C = game("t_private_gate")
        r = run(C, "I tie my rope across the gate to bar it.", {"uses": [code(C, f"pack:{C.goods['rope'].uid}")], "changes": [
            {"target": code(C, C.gate.ref), "becomes": "state", "state": "barred", "because": "skill"}]})
        check("...an act the change carries (the rope and the gate) is not marked private", r.personal is False and "barred" in " ".join(r.page),
              (r.personal, r.page))
        C.g.close()
    with keyed(False):
        C = game("t_private_off")
        r = run(C, "I use my healing draught to clean the wound.", {"needs": [need("healing draught", "from your pack")]})
        check("key off, the same line as today: its need made, the step not marked private", r.personal is False and r.made, (r.personal, r.made))
        C.g.close()


for name, fn in (("frozen", frozen), ("off_lines", off_lines), ("h_rows", h_rows), ("caps_and_repeats", caps_and_repeats),
                 ("second_character", second_character), ("table", table), ("rolled", rolled), ("kept_rulings", kept_rulings),
                 ("relief", relief), ("through_play", through_play), ("data", data), ("evaluation", evaluation),
                 ("review_fixes", review_fixes), ("round_one", round_one)):
    case(name, fn)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
