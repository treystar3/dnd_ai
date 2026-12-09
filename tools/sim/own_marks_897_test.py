"""(f897) An act that would use up, give away or change a thing the player holds is refused, and the thing kept; a good used up goes to
the use path (docs/design/77 "f897", approved by the owner on 2026-12-08 with Q52 (a), Q53 and Q55 (a)). With f894's key on, a thing
the character holds is used by its code; but an act that would use it up, give it away or change it ("I pour my healing draught over
the wound", "I sharpen my sword", "I tie my rope to the post and leave it") was told only as a use: the act stood, and the draught stayed
in the pack. Behind a second key (act.yaml held_changes, needing held_codes, shipped off) changes.yaml holds three words that land only
on what the character holds, spent, given and altered, each with an `about` the request prints; the ruling marks a held thing by its
code, and any mark settles the act in decide, right after a no and before the deadly warning, before anything is made, applied or
rolled: a ruling of nothing but spent marks on food or consumables of the pack hands each good to the use path (on_use), and every other
marked act is refused with held_kept, the thing kept and no minute spent.
Held here, each case alone in a fresh game, the keys switched in act.A as own_things_894 switches its one:
- both keys off, and held_codes on with held_changes off: the request, the instructions, the contract's change names and the grammar
  of a plain and a scoped ask byte for byte the hashes taken from the code before the build (f894's own frozen hashes re-checked); a
  ruling naming "spent" fails validation; think_ab scores each recorded act ruling by the change words its own request was offered
- both on: the CHANGES block lists the three with their about; the grammar offers them on the h codes and on no other kind; a scoped
  c209 ask (no h row) byte for byte as with held_codes alone; ruled_key's second mark
- both on, stubbed rulings: every row of the plan's table, and the review's cases: the pack, gear and hands unchanged on a refusal; no
  need made, no die drawn and no "Attempt:" line; a mark beside a moment, a body feat, a need, a place effect; a mark on an h code
  not in uses; two marks; a worn thing and a key item; the NOT DONE row; no minute; a handed use's own outcome, its five minutes, its
  beats and its finished clause; a tome and the codex; salt and lamp oil; a draught poured on Bram three ways and on a situation's
  person; two lots of one good; a spent mark beside a check, a need, another change kept or dropped; a road option and a road stop; a
  taken-up act; c210's relief; a retype; a second character's things; one handed and one refused line through ws.play
- the goals review's round one: a spent mark naming a recipient the use path cannot take (a part, a thing lying here, a held thing, a
  companion who is no permanent hire, a situation's person not here) hands nothing and is refused, the draught kept, no one healed;
  the situation's person check on a part whose person is not p1; the deadly drop's unmarked control; the hand-off word checked at
  startup
- act.yaml's key and spent kinds, changes.yaml's three words and told.yaml's held_kept, checked at startup
- tools/ruling_eval.py offline: handed (the use path's own outcome apart), kept and the marks counts as the cases say, any held thing
  marked on a use-only line counted wrongly marked, the lines tagged `from: f897` on a held line apart from f894's; --held-changes
  needs --held; a refusal by marks counted a no; data/replay/held_cases.yaml's `marks` on every case and its thirteen tagged lines
Run: python tools/sim/own_marks_897_test.py"""
import copy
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
import config
from core.models import KeyItem
from engine import act, body, checks, features, inventory as inv, items, ledger, objects, pools, pulse, targets, told
from llm.contracts import ActionIntent, ActRuling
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


KEYS = ("held_codes", "held_changes")
SHIPPED = {k: act.A.get(k, "absent") for k in KEYS}


class keyed:
    """act.yaml's held_codes and held_changes set for a block (None: taken out), and put back as they were (absent stays absent)."""
    def __init__(self, codes, changes):
        self.want = {"held_codes": codes, "held_changes": changes}

    def __enter__(self):
        self.was = {k: (k in act.A, act.A.get(k)) for k in KEYS}
        for k, v in self.want.items():
            if v is None:
                act.A.pop(k, None)
            else:
                act.A[k] = v

    def __exit__(self, *a):
        for k, (had, v) in self.was.items():
            if had:
                act.A[k] = v
            else:
                act.A.pop(k, None)


MARKS = ["spent", "given", "altered"]
ABOUT = {"spent": "used up: eaten, drunk, poured out, burned", "given": "handed over, or left somewhere: tied, dropped, thrown",
         "altered": "changed: sharpened, engraved, bent, broken, painted"}
HELD_KEPT = ["No, you'd rather keep your {thing}.", "You'd sooner keep your {thing}.", "You leave your {thing} alone."]
HELD_USED = ["Your {thing} comes in handy.", "You put your {thing} to work.", "You turn to your {thing}."]
ASKED = "for you or for someone else"
UNSETTLED = act.A["unsettled"]
BASE = {"sense": "yes", "why": "simple", "uses": [], "requires": [], "changes": [], "needs": [], "fail": "noticed", "works": "It is done."}
LETTER = "Sealed letter to Orenna"
BRAM = {"id": "h897", "name": "Bram Tolley", "role": "fighter", "level": 2, "permanent": True, "rank": "F", "bond": 12, "pronoun": "he",
        "hp_frac": 0.5, "hp_at": 0, "memories": [], "said": [], "talk": [], "blurb": "a sellsword"}
# (f897) a companion hired for the road, not a permanent hire: a c row, but no one the use path reads (party_actions hire_by_id)
DARA = {"id": "h898", "name": "Dara Venn", "role": "porter", "level": 1, "hp_frac": 0.5, "hp_at": 0, "memories": [], "said": [], "talk": [],
        "blurb": "a hired porter"}
# (f897) the change words every act ruling's request offered before the build, in order (changes.yaml)
TODAY_WORDS = ["believes", "doubts", "warmer", "colder", "afraid", "angry", "grateful", "open", "wary", "hostile", "refusing", "terrified",
               "committed", "flees", "surrenders", "joins", "warns", "safe", "lifted", "given_up", "lost", "tested", "moved", "broken",
               "mended", "found", "destroyed", "state", "access", "hidden_here"]


def need(name, where, what=""):
    return {"kind": "thing", "name": name, "what": what or name, "where": where}


def mark(code, word, **kw):
    return {"target": code, "becomes": word, "because": "goods", **kw}


def lines_of(kind, thing):
    return [x.format(thing=thing) for x in told.T.get(kind) or HELD_KEPT]


def kept_line(thing):
    return [x.format(thing=thing) for x in HELD_KEPT]


def used_line(thing):
    return [x.format(thing=thing) for x in HELD_USED]


def game(name, *, pack=(("healing_draught", 1), ("rope", 2), ("torch", 1), ("salt", 1)), keys=(LETTER, "the cellar key"),
         hand=("a brass spyglass",), people=True, bram=False, hurt=False, party=()):
    """A fresh game at the trading square, as own_things_894 makes it: the warrior's copper longsword (main hand) and a rawhide jerkin
    (body), a pack of goods, key items, a thing in hand, and with `people` a guard here, the yard gate and a stout plank lying here;
    with `bram` a hurt companion, Bram, with the character; with `hurt` the character at half health."""
    g = simlib.campaign("own_marks_897_" + name, seed=3, location="trading_square")
    ws, store = g.scene, g.store
    ws.enter("trading_square")
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    simlib.notes_seen(ws)
    c = ws.player.character
    sword = c.equipment["main_hand"]
    jerkin = items.make("leather")
    c.equipment = {"body": jerkin, "main_hand": sword}
    c.inventory = [inv.make_good(gid, q) for gid, q in pack]
    c.key_items = [KeyItem(id=k.lower().replace(" ", "_"), name=k) for k in keys]
    members = ([dict(BRAM)] if bram else []) + [dict(m) for m in party]
    if members:
        ws.player.party, ws.player.party_mode = members, "with"
    if hurt:
        c.health = pools.maximum(c, "health") // 2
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


def h(C, good):
    """The h code of a good of the pack, by its good id."""
    return code(C, f"pack:{C.goods[good].uid}")


def pack_of(ws, who=None):
    return [(i.name, i.quantity) for i in ws.player_of(who or ws.acting).character.inventory]


def worn_of(ws, who=None):
    return {s: i.name for s, i in ws.player_of(who or ws.acting).character.equipment.items()}


def run(C, text, ruling, *, said=None, actor=None, roll=None, via_step=False, feat=None, on_use=None):
    """One line's other step in its own operation: through ws.on_other as carried_706 drives it, or (via_step) through the scene's
    whole step (run_step: its minutes, its beats, its finished clause). What it returns: the page, the narrator's words, what was made,
    the pack, the gear, the things in hand, the character's health, the act rulings asked, the dice drawn, the minutes, the step's
    flags, the turn's rows and the operation's finished clauses."""
    ws, store = C.ws, C.store
    stub.act_ruling = {**BASE, **ruling}
    said = said or text.rstrip(".")
    step = ActionIntent(kind="other", summary=said)
    ws.plan_now, ws.step, ws.halted = [step], step, False
    who = actor or ws.acting
    place = ws.player_of(who).location
    before = {o.ref for o in objects.here(store, place, ws.minutes)}
    was_pack, was_worn, was_hand = pack_of(ws, who), worn_of(ws, who), sorted(e.ref for e in objects.carried(store, who))
    was_health = ws.player_of(who).character.health
    asked = stub.calls.get("ActRuling", 0)
    k, t0, m0 = len(shown), len(C.told), ws.minutes
    dice = []
    real_roll = checks.roll

    def rolled(*a, **kw):
        dice.append(1)
        return (roll, 1) if roll else real_roll(*a, **kw)
    ledger.begin()
    with patch("engine.checks.roll", rolled), (patch.object(body, "reading", lambda *a, **kw: feat) if feat else nullcontext()), \
            (patch.object(ws, "on_use", on_use) if on_use else nullcontext()):
        with ws.operation("action:other", text) as op:
            if actor:
                act.act(ws, actor, said, text)
            elif via_step:
                ws.run_step(0, [step], text)
            else:
                ws.on_other(step, text)
    turn = ledger.this_turn()
    return types.SimpleNamespace(
        page=[t for kind, t in shown[k:] if kind != "narrate"], told=" ".join(C.told[t0:]),
        made=[o.name for o in objects.here(store, place, ws.minutes) if o.ref not in before] + [r.get("say", "") for r in turn
                                                                                                  if r.get("kind") == "made"],
        pack=(was_pack, pack_of(ws, who)), worn=(was_worn, worn_of(ws, who)),
        hand=(was_hand, sorted(e.ref for e in objects.carried(store, who))), health=(was_health, ws.player_of(who).character.health),
        asked=stub.calls.get("ActRuling", 0) - asked, dice=len(dice), minutes=ws.minutes - m0,
        unsettled=getattr(step, "_improv_unsettled", False), personal=getattr(step, "_improv_personal", False), rows=turn,
        refused=[r for r in turn if r.get("kind") == "refused"], did=list(getattr(op, "did", []) or []), state=getattr(op, "state", ""))


def one_of(lines, page):
    return any(x in page for x in lines)


def untouched(r):
    return not r.made and r.pack[0] == r.pack[1] and r.worn[0] == r.worn[1] and r.hand[0] == r.hand[1]


def refused_kept(r, thing):
    """Refused with held_kept naming the thing, nothing made and nothing of the character's moved, no die drawn, no 'Attempt:' line."""
    return (one_of(kept_line(thing), r.page) and untouched(r) and r.dice == 0 and not any("Attempt:" in x for x in r.page)
            and "WORKS" not in r.told and "WHAT IS DIFFERENT NOW" not in r.told and len(r.refused) == 1)


def quantity(ws, good, who=None):
    return sum(i.quantity for i in ws.player_of(who or ws.acting).character.inventory if i.good == good)


def sha(x):
    return hashlib.sha256(x.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- the keys off, and held_codes alone: byte for byte as before f897
WORDS, TEXT = "pry the lid open with my sword", "I pry the lid open with my sword."
# (f894) own_things_894_test.py's frozen key-off hashes, taken on 2026-12-08 before f894: re-checked here
F894 = {
    "plain": {"instructions": "47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3",
              "message": "013e5c3e350abab4aa4317eaf4d4d164d7ce49637a739f68f2bcab014c7a97a5",
              "grammar": "f81610b0603b97e6995bcdb3601e3dc86360429f3bc8c5e45338808629e0f9ab"},
    "scoped": {"instructions": "47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3",
               "message": "4978b04ece03558f0e72c9c5a553b826cc9949599e2fbea1a360e1d008c466fd",
               "grammar": "f81610b0603b97e6995bcdb3601e3dc86360429f3bc8c5e45338808629e0f9ab"},
}
# (f897) taken on 2026-12-08 from this tree (337079f) before any f897 line was written: sha256 of what act.ask sends (the contract's
# change names are its validation context's), for the keys off and for held_codes on with held_changes off ("bare": c209's scoped
# scene, TARGETS with no h row)
FROZEN = {
    "off": {
        "plain": {"instructions": "47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3",
                  "message": "013e5c3e350abab4aa4317eaf4d4d164d7ce49637a739f68f2bcab014c7a97a5",
                  "grammar": "f81610b0603b97e6995bcdb3601e3dc86360429f3bc8c5e45338808629e0f9ab",
                  "changes": "5d9193f6340124015a72ab1fc949dbf881408e5fc36c1af7cadb3082f304cdd8"},
        "scoped": {"instructions": "47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3",
                   "message": "4978b04ece03558f0e72c9c5a553b826cc9949599e2fbea1a360e1d008c466fd",
                   "grammar": "f81610b0603b97e6995bcdb3601e3dc86360429f3bc8c5e45338808629e0f9ab",
                   "changes": "5d9193f6340124015a72ab1fc949dbf881408e5fc36c1af7cadb3082f304cdd8"}},
    "codes": {
        "plain": {"instructions": "84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a",
                  "message": "d98a7da1b9674655abfe057b2fd80c76fa2e2a28dca0a971cff8f619f794030d",
                  "grammar": "5fd45029f4935abd231933376244c5e775f2ec749dc2a719b211d1bcb90b89bc",
                  "changes": "5d9193f6340124015a72ab1fc949dbf881408e5fc36c1af7cadb3082f304cdd8"},
        "scoped": {"instructions": "84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a",
                   "message": "8282788bb3efc3e847939f4d941723a0e72c272f1ea36f6476d4448af1dd61b3",
                   "grammar": "5fd45029f4935abd231933376244c5e775f2ec749dc2a719b211d1bcb90b89bc",
                   "changes": "5d9193f6340124015a72ab1fc949dbf881408e5fc36c1af7cadb3082f304cdd8"},
        "bare": {"instructions": "47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3",
                 "message": "4978b04ece03558f0e72c9c5a553b826cc9949599e2fbea1a360e1d008c466fd",
                 "grammar": "f81610b0603b97e6995bcdb3601e3dc86360429f3bc8c5e45338808629e0f9ab",
                 "changes": "5d9193f6340124015a72ab1fc949dbf881408e5fc36c1af7cadb3082f304cdd8"}},
}


def sent(ws, T, scoped):
    """What act.ask sends the gateway, recorded and hashed; the call refused so nothing else runs."""
    from llm.gateway import LLMError
    got = {}

    def fake(task, system, user, schema, *a, **k):
        got.update(instructions=system, message=str(user), grammar=json.dumps(schema.model_json_schema(), sort_keys=True),
                   changes=json.dumps((k.get("validation_context") or {}).get("changes")))
        raise LLMError("f897 frozen")
    with patch("llm.gateway.generate", fake):
        out = act.ask(ws, ws.acting, T, WORDS, TEXT, scoped=scoped)
    return out, got


def bare(T):
    return targets.Targets([t for t in T.rows if t.kind != "held"])


def spent_refused(ws, T, at):
    """A ruling naming "spent" on this code, validated as the gateway validates it: the fault, or the ruling."""
    return tried(lambda: ActRuling.model_validate({**BASE, "changes": [mark(at, "spent")]}, context=act.context(ws, T)))


def frozen():
    C = game("frozen")
    ws = C.ws
    for (codes, changes), label in (((None, None), "both unset"), ((False, False), "both off"), ((False, None), "held_codes off alone")):
        with keyed(codes, changes):
            T = targets.targets_for(ws, ws.acting)
            for kind in ("plain", "scoped"):
                out, got = sent(ws, T, kind == "scoped")
                now = {k: sha(v) for k, v in got.items()}
                check(f"keys {label}, a {kind} ask: the request, the instructions, the contract's change names and the grammar are byte "
                      "for byte those taken before the build", out is None and now == FROZEN["off"][kind], json.dumps({kind: now}))
                check(f"...and f894's own frozen hashes of it hold", {k: now.get(k) for k in F894[kind]} == F894[kind], now)
            check(f"keys {label}: the contract's change names are today's words, no mark among them",
                  act.context(ws, T)["changes"] == TODAY_WORDS, act.context(ws, T)["changes"])
            got = spent_refused(ws, T, "p1")
            check(f"keys {label}: a ruling naming 'spent' fails validation, as an unknown word does today",
                  isinstance(got, str) and "becomes is one of CHANGES" in got, got)
            check(f"keys {label}: the kept key is the words' own", act.ruled_key(ws, ws.acting, TEXT) == act.words_key(TEXT),
                  act.ruled_key(ws, ws.acting, TEXT))
    for changes, label in ((None, "held_codes on, held_changes unset"), (False, "held_codes on, held_changes off")):
        with keyed(True, changes):
            T = targets.targets_for(ws, ws.acting)
            for kind, TT, scoped in (("plain", T, False), ("scoped", T, True), ("bare", bare(T), True)):
                out, got = sent(ws, TT, scoped)
                now = {k: sha(v) for k, v in got.items()}
                check(f"{label}, a {kind} ask: byte for byte as taken before the build", out is None and now == FROZEN["codes"][kind],
                      json.dumps({kind: now}))
            hs = [t.code for t in T.rows if t.kind == "held"]
            got = spent_refused(ws, T, hs[0] if hs else "h1")
            check(f"{label}: a ruling naming 'spent' on an h code fails validation", isinstance(got, str) and "becomes is one of CHANGES" in got,
                  got)
            check(f"{label}: the kept key carries f894's mark alone", act.ruled_key(ws, ws.acting, TEXT) == act.words_key(TEXT) + "|held",
                  act.ruled_key(ws, ws.acting, TEXT))
    C.g.close()


def think_ab_scoring():
    from tools import think_ab
    recorded = [r for r in think_ab.recorded_rows(ROOT / "data" / "replay" / "sessions") if r.get("title") == "ActRuling"]
    offered = [tried(lambda r=r: think_ab.context_of("ActRuling", r.get("request"))["changes"]) for r in recorded]
    check("think_ab scores each recorded act ruling against the change words its own request was offered: today's, no mark among them",
          len(recorded) >= 3 and all(x == TODAY_WORDS for x in offered), offered[:1])
    r = next((r for r in recorded if think_ab.codes_of(r.get("request"))), None)
    at = think_ab.codes_of(r.get("request"))[0] if r else "p1"
    spent = json.dumps({"sense": "yes", "works": "x", "changes": [mark(at, "spent")]})
    plain = json.dumps({"sense": "yes", "works": "x"})
    check("...so a key-off request's ruling naming 'spent' is scored invalid, and a plain yes valid, as before",
          r is not None and think_ab.score("ActRuling", spent, "{}", r["request"])["valid"] is False
          and think_ab.score("ActRuling", plain, "{}", r["request"])["valid"] is True, at)


# ---------------------------------------------------------------- both keys on: what the ruling is offered
def both_on():
    C = game("on")
    ws = C.ws
    with keyed(True, False):
        T0 = targets.targets_for(ws, ws.acting)
        _, alone = sent(ws, T0, False)
        names0 = act.context(ws, T0)["changes"]
        grammar0 = act.shape(ws, T0).model_json_schema()
        key0 = act.ruled_key(ws, ws.acting, TEXT)
    with keyed(True, True):
        T = targets.targets_for(ws, ws.acting)
        _, got = sent(ws, T, False)
        msg = got.get("message", "")
        three = [f"  {w}: on held ({ABOUT[w]})" for w in MARKS]
        block = msg.split("CHANGES:\n", 1)[-1].split("\nBECOMES", 1)[0].split("\n")
        check("both on: the CHANGES block lists the three, each on held with its about, after today's words", block[-3:] == three
              and block[:-3] == [x for x in alone.get("message", "").split("CHANGES:\n", 1)[-1].split("\nBECOMES", 1)[0].split("\n")], block)
        check("...and the rest of the request is as with held_codes alone", msg.replace("\n" + "\n".join(three), "") == alone.get("message"))
        check("...the instructions as with held_codes alone (the words' meaning is data, no new sentence)",
              got.get("instructions") == alone.get("instructions") and sha(got.get("instructions", "")) == (FROZEN["codes"]["plain"] or {}).get("instructions"))
        names = act.context(ws, T)["changes"]
        check("the contract's change names: held_codes alone's, and the three", names == names0 + MARKS, names)
        schema = act.shape(ws, T).model_json_schema()
        variants = schema["anyOf"][0]["properties"]["changes"]["items"].get("anyOf", [])
        hs = [t.code for t in T.rows if t.kind == "held"]
        on_held = [v for v in variants if set(v["properties"]["becomes"]["enum"]) & set(MARKS)]
        check("the grammar offers the three on the h codes, in a variant of their own, and on no other kind", len(on_held) == 1
              and on_held[0]["properties"]["target"]["enum"] == hs and on_held[0]["properties"]["becomes"]["enum"] == MARKS,
              [v["properties"]["target"]["enum"] for v in on_held])
        check("...every other variant as with held_codes alone", [v for v in variants if v not in on_held]
              == grammar0["anyOf"][0]["properties"]["changes"]["items"].get("anyOf", []))
        _, scoped = sent(ws, bare(T), True)
        check("a scoped c209 ask (no h row) is byte for byte as with held_codes alone", {k: sha(v) for k, v in scoped.items()} == FROZEN["codes"]["bare"],
              {k: sha(v) for k, v in scoped.items()})
        key = act.ruled_key(ws, ws.acting, TEXT)
        check("ruled_key carries a second mark: a ruling kept without marks is not reused with them", key != key0 and key.startswith(key0),
              (key0, key))
    C.g.close()


# ---------------------------------------------------------------- both on: the plan's table, row by row
def table():
    with keyed(True, True):
        C = game("t_ration", pack=(("trail_ration", 2), ("rope", 1)))
        r = run(C, "I eat one of my trail rations.", {"uses": [h(C, "trail_ration")], "changes": [mark(h(C, "trail_ration"), "spent")]},
                via_step=True)
        check("both on, 'I eat one of my trail rations.' (spent): the use path eats one, as 'use my trail ration' does",
              quantity(C.ws, "trail_ration") == 1 and "The player uses the trail ration" in r.told and not one_of(kept_line("trail ration"), r.page)
              and not r.made and r.dice == 0, (r.page, r.told[-300:], pack_of(C.ws)))
        check("...the step's five minutes passing as an improvised step's do, its finished clause recorded", r.minutes == 5 and not r.unsettled
              and r.did and r.state == "committed", (r.minutes, r.unsettled, r.did, r.state))
        C.g.close()
        C = game("t_pour", hurt=True)
        r = run(C, "I pour my healing draught over the wound.", {"uses": [h(C, "healing_draught")], "changes": [mark(h(C, "healing_draught"), "spent")]})
        check("both on, 'I pour my healing draught over the wound.' (spent), hurt: the use path heals, one draught gone",
              r.health[1] > r.health[0] and quantity(C.ws, "healing_draught") == 0 and "The player uses the healing draught" in r.told, (r.health, r.page))
        C.g.close()
        C = game("t_pour_full")
        r = run(C, "I pour my healing draught over the wound.", {"uses": [h(C, "healing_draught")], "changes": [mark(h(C, "healing_draught"), "spent")]})
        check("...the same at full health: the use path's f890 line, nothing spent", one_of(lines_of("use_does_nothing", "healing draught"), r.page)
              and quantity(C.ws, "healing_draught") == 1 and not one_of(kept_line("healing draught"), r.page), r.page)
        C.g.close()
        C = game("t_salt")
        r = run(C, "I scatter my salt across the doorway.", {"uses": [h(C, "salt")], "changes": [mark(h(C, "salt"), "spent")]}, via_step=True)
        check("both on, 'I scatter my salt across the doorway.' (spent on a trade good): held_kept, the salt kept, no minute",
              refused_kept(r, "salt") and r.minutes == 0 and r.unsettled and not any("can't be used" in x for x in r.page), (r.page, r.minutes))
        C.g.close()
        for tag, text, on_mark, want in (
                ("named", "I pour my healing draught over Bram's gash.", {"about": "c1"}, "healed"),
                ("his", "I pour my draught over his gash.", {"about": "c1"}, "asked"),
                ("none", "I pour my healing draught over Bram's gash.", {}, "asked")):
            C = game("t_bram_" + tag, bram=True)
            hd = h(C, "healing_draught")
            r = run(C, text, {"uses": [hd], "changes": [mark(hd, "spent", **on_mark)]})
            frac = C.ws.player.party[0].get("hp_frac")
            if want == "healed":
                check(f"both on, {text!r} (spent, `about` Bram's row): the use path on Bram, he is healed, the draught gone, the player's health "
                      "as it was", frac > 0.5 and quantity(C.ws, "healing_draught") == 0 and r.health[0] == r.health[1], (frac, r.page))
            else:
                check(f"both on, {text!r} ({'Bram on the mark' if on_mark else 'no person on the mark'}): the use path asks whose it is, "
                      "never guessing; the draught kept", any(ASKED in x for x in r.page) and frac == 0.5 and quantity(C.ws, "healing_draught") == 1,
                      (frac, r.page))
            C.g.close()
        for tag, text, check_ in (("drip", "I carefully drip my draught into the cut.", "dexterity"),     # (f897) the game's checks
                                  ("gulp", "I gulp my draught and keep climbing.", "strength")):
            C = game("t_" + tag, hurt=True)
            hd = h(C, "healing_draught")
            r = run(C, text, {"sense": "cost", "stakes": {"check": check_, "hard": "fair"}, "uses": [hd], "changes": [mark(hd, "spent")]},
                    roll="success")
            check(f"both on, {text!r} (spent; a check on {check_}): refused with held_kept (Q55), nothing rolled",
                  refused_kept(r, "healing draught") and r.health[0] == r.health[1], (r.page, r.dice))
            C.g.close()
        C = game("t_tome", pack=(("tome_second_circle", 1), ("codex", 1)))
        for good, plain in (("tome_second_circle", "tome of the second circle"), ("codex", "sealed codex")):
            m0 = C.ws.minutes
            r = run(C, f"I burn my {plain}.", {"uses": [h(C, good)], "changes": [mark(h(C, good), "spent")]})
            check(f"both on, 'I burn my {plain}.' (spent on a {inv.GOODS[good].kind}): held_kept, nothing read and no hour passed",
                  refused_kept(r, plain) and C.ws.minutes == m0, (r.page, C.ws.minutes - m0))
        C.g.close()
        C = game("t_sharpen")
        hs = code(C, f"worn:{C.sword.uid}")
        r = run(C, "I sharpen my sword on the step.", {"uses": [hs], "changes": [mark(hs, "altered", because="skill")]}, via_step=True)
        check("both on, 'I sharpen my sword on the step.' (altered on the sword): held_kept for the copper longsword, the sword worn, no minute",
              refused_kept(r, "copper longsword") and r.minutes == 0, (r.page, r.minutes))
        C.g.close()
        C = game("t_post")
        hr = h(C, "rope")
        r = run(C, "I tie my rope to the post and walk off.", {"uses": [hr], "changes": [mark(hr, "given")]})
        check("both on, 'I tie my rope to the post and walk off.' (given on the rope): refused, the rope kept", refused_kept(r, "rope"), r.page)
        C.g.close()
        for tag, marked in (("marked", True), ("plain", False)):
            C = game("t_gate_" + tag)
            hr, f = h(C, "rope"), code(C, C.gate.ref)
            r = run(C, "I tie my rope across the gate to bar it.", {"uses": [hr], "changes": [
                {"target": f, "becomes": "state", "state": "barred", "because": "skill"}, *([mark(hr, "given")] if marked else [])]})
            barred = "barred" in features.now_of(C.store.load_entity(C.gate.ref), C.ws.minutes) or C.store.load_entity(C.gate.ref).state == "barred"
            if marked:
                check("both on, 'I tie my rope across the gate to bar it.' (the gate barred; given on the rope): refused (Q51 b), the gate "
                      "not barred, the rope kept", refused_kept(r, "rope") and not barred, (r.page, barred))
            else:
                check("...the same with no mark: works, the gate barred", barred and not r.refused, (r.page, barred))
            C.g.close()
        C = game("t_dagger")
        dagger = items.make("dagger")
        C.ws.player.character.inventory.append(dagger)
        C.store.save_player(C.ws.player)
        hd_ = code(C, f"pack:{dagger.uid}")
        from engine import regard
        view = lambda: regard.of(C.ws.npc_by_id("wren894"), C.ws.acting).model_dump()
        was = view()
        r = run(C, "I hand the chief my dagger as a token.", {"uses": [hd_, "p1"], "changes": [
            mark(hd_, "given", who="p1"), {"target": "p1", "becomes": "warmer", "because": "goods"}]})
        check("both on, 'I hand the chief my dagger as a token.' (given on it; the chief won over): refused, the dagger kept, no one won over",
              refused_kept(r, "copper dagger") and "warmer" not in r.told and view() == was, (r.page, r.told[-300:], view(), was))
        C.g.close()
        C = game("t_badge")
        C.ws.player.character.key_items.append(KeyItem(id="guild_badge", name="guild badge (rank E)"))
        C.store.save_player(C.ws.player)
        hb = code(C, "key:guild_badge")
        r = run(C, "I scratch my name into my guild badge.", {"uses": [hb], "changes": [mark(hb, "altered", because="skill")]})
        check("both on, 'I scratch my name into my guild badge.' (altered on a key item): held_kept for the guild badge, never its rank",
              refused_kept(r, "guild badge") and not any("rank" in x for x in r.page), r.page)
        C.g.close()
        C = game("t_deadly")
        hr = h(C, "rope")
        r = run(C, "I tie my rope to the rail and climb down.", {"uses": [hr], "changes": [mark(hr, "given")]}, feat=body.read("drop", 90))
        check("both on, 'I tie my rope to the rail and climb down.' (given on the rope; a deadly drop): refused before any warning (M4)",
              refused_kept(r, "rope") and C.store.load_fall_warned() == {} and not any("kill" in x for x in r.page) and "edge" not in r.told,
              (r.page, C.store.load_fall_warned()))
        C.g.close()
        C = game("t_deadly_plain")
        r = run(C, "I tie my rope to the rail and climb down.", {"uses": [h(C, "rope")]}, feat=body.read("drop", 90))
        check("...the same ruling with no mark is warned of the drop (the control: the feat is deadly)", C.store.load_fall_warned() != {}
              and not r.refused, (r.page, C.store.load_fall_warned()))
        C.g.close()
        C = game("t_use")
        r = run(C, "I use my healing draught to clean the wound.", {"uses": [h(C, "healing_draught")]})
        check("both on, 'I use my healing draught to clean the wound.' (used, no mark): used, as f894", one_of(used_line("healing draught"), r.page)
              and untouched(r) and not r.refused, r.page)
        C.g.close()
        C = game("t_retype")
        hs = code(C, f"worn:{C.sword.uid}")
        first = run(C, "I sharpen my sword.", {"uses": [hs], "changes": [mark(hs, "altered", because="skill")]})
        again = run(C, "I sharpen my sword.", {"uses": [hs], "changes": [mark(hs, "altered", because="skill")]})
        check("both on, a refused line typed again: refused again, from the kept ruling, no model call", first.asked == 1 and again.asked == 0
              and refused_kept(again, "copper longsword"), (first.asked, again.asked, again.page))
        C.g.close()
    with keyed(True, False):
        C = game("t_codes_alone")
        hs = code(C, f"worn:{C.sword.uid}")
        r = run(C, "I sharpen my sword.", {"uses": [hs]})
        check("held_changes off, held_codes on, 'I sharpen my sword.': used, as f894", one_of(used_line("copper longsword"), r.page) and not r.refused,
              r.page)
        r = run(C, "I sharpen my sword on the step.", {"uses": [hs], "changes": [mark(hs, "altered", because="skill")]})
        check("...a ruling naming 'altered' is no ruling with that key off: the act waits for one, nothing refused or changed",
              "HAS NOT DECIDED" in r.told and not r.refused and untouched(r), (r.page, r.told[-300:]))
        C.g.close()
    with keyed(False, False):
        C = game("t_off")
        r = run(C, "I pour my healing draught over the wound.", {"needs": [need("healing draught", "from your pack")]})
        check("both keys off, 'I pour my healing draught over the wound.': as today (a second draught made, the pack untouched)",
              any("healing draught" in x for x in r.made) and r.pack[0] == r.pack[1] and not r.refused, (r.made, r.pack))
        C.g.close()


# ---------------------------------------------------------------- both on: the review's cases
def review_cases():
    with keyed(True, True):
        C = game("x_rolled")
        hs = code(C, f"worn:{C.sword.uid}")
        r = run(C, "I pry the lid open with my sword.", {"sense": "cost", "stakes": {"check": "strength", "hard": "fair"}, "fail": "time_lost",
                                                        "uses": [hs], "needs": [need("a crowbar", "by the crates")],
                                                        "changes": [mark(hs, "altered", because="force")]}, roll="success")
        check("both on, a rolled act with a mark and a need: refused, no need made, no die drawn and no 'Attempt:' line",
              refused_kept(r, "copper longsword"), (r.page, r.made, r.dice))
        C.g.close()
        C = game("x_moment")
        hr = h(C, "rope")
        r = run(C, "I press my ear to the yard gate.", {"uses": [code(C, C.gate.ref)], "changes": [mark(hr, "given")]})
        check("a mark beside a moment (a listen at the gate): refused, the moment does not carry it", refused_kept(r, "rope")
              and "listen" not in r.told, (r.page, r.told[-300:]))
        C.g.close()
        C = game("x_feat")
        hr = h(C, "rope")
        r = run(C, "I lift the cart off the road with my rope.", {"uses": [hr], "changes": [mark(hr, "given")]}, feat=body.read("lift", 30))
        check("a mark beside a body feat: refused, nothing rolled", refused_kept(r, "rope"), (r.page, r.dice))
        C.g.close()
        C = game("x_need", hurt=True)
        hd = h(C, "healing_draught")
        r = run(C, "I pour my healing draught on a clean rag and dab the cut.", {"uses": [hd], "needs": [need("a clean rag", "from the line")],
                                                                                "changes": [mark(hd, "spent")]})
        check("a spent mark beside a need: refused, the need not made, the draught kept", refused_kept(r, "healing draught") and r.health[0] == r.health[1],
              (r.page, r.made))
        C.g.close()
        C = game("x_place_effect", hurt=True)
        hd = h(C, "healing_draught")
        text = "I pour my healing draught along the doorstep."
        effect = {"effect": "signal", "target": "actor", "subject": "the doorstep", "source": text, "eligibility": "unconditional"}
        with patch.object(config, "IMPROVISED_EFFECT_CHOICES", True):
            r = run(C, text, {"uses": [hd], "changes": [mark(hd, "spent")], "place_effect": effect})
        check("a spent mark beside a place effect: refused, nothing of it made", refused_kept(r, "healing draught") and r.health[0] == r.health[1],
              (r.page, r.told[-300:]))
        C.g.close()
        C = game("x_not_in_uses")
        hs = code(C, f"worn:{C.sword.uid}")
        r = run(C, "I sharpen my sword.", {"changes": [mark(hs, "altered", because="skill")]})
        check("a mark on an h code not in uses: refused", refused_kept(r, "copper longsword"), r.page)
        C.g.close()
        C = game("x_two")
        hr, ht = h(C, "rope"), h(C, "torch")
        r = run(C, "I leave my rope and torch by the door.", {"uses": [hr, ht], "changes": [mark(hr, "given"), mark(ht, "given")]})
        check("two marks: one refusal that names both", refused_kept(r, "rope and torch"), r.page)
        row = r.refused[0] if r.refused else {}
        check("...the turn's record keeps a NOT DONE row of the step, its reason the held_kept line",
              str(row.get("say", "")).startswith("NOT DONE, never show it done: I leave my rope and torch by the door (")
              and any(x.rstrip(".") == row.get("why") for x in kept_line("rope and torch")), row)
        C.g.close()
        C = game("x_jerkin")
        hj = code(C, f"worn:{C.jerkin.uid}")
        r = run(C, "I cut the sleeves off my jerkin.", {"uses": [hj], "changes": [mark(hj, "altered", because="skill")]})
        check("a worn thing marked (the jerkin, by its own name): refused, still worn", refused_kept(r, "rawhide jerkin"), r.page)
        C.g.close()
        C = game("x_letter")
        hl = code(C, "key:sealed_letter_to_orenna")
        r = run(C, "I slip the letter under the guard's door.", {"uses": [hl], "changes": [mark(hl, "given")]})
        check("a key item marked (given): refused, kept, its capitals kept", refused_kept(r, LETTER), r.page)
        C.g.close()
        C = game("x_lamp", pack=(("lamp_oil", 1), ("salt", 1)))
        for good in ("lamp_oil", "salt"):
            plain = inv.GOODS[good].name
            r = run(C, f"I pour my {plain} over the step.", {"uses": [h(C, good)], "changes": [mark(h(C, good), "spent")]})
            check(f"{plain} marked spent: held_kept, never the use path's 'can't be used like that'", refused_kept(r, plain)
                  and not any("can't be used" in x for x in r.page), r.page)
        C.g.close()
        for tag, extra in (("a check", lambda hd: {"sense": "cost", "stakes": {"check": "dexterity", "hard": "fair"}}),
                           ("a need", lambda hd: {"needs": [need("a basin of water", "by the well")]}),
                           ("another change kept", lambda hd: {"changes": [mark(hd, "spent"), {"target": "p1", "becomes": "grateful",
                                                                                                "because": "goods"}]}),
                           ("another change dropped", lambda hd: {"changes": [mark(hd, "spent"), {"target": "c1", "becomes": "grateful",
                                                                                                   "because": "goods"}]})):
            C = game("x_beside_" + tag.replace(" ", "_"), hurt=True, bram=True)
            hd = h(C, "healing_draught")
            r = run(C, f"I tip my healing draught over the cut ({tag}).", {"uses": [hd], "changes": [mark(hd, "spent")], **extra(hd)},
                    roll="success")
            check(f"a spent mark beside {tag}: refused, the draught kept, nothing of it made", refused_kept(r, "healing draught")
                  and r.health[0] == r.health[1] and "grateful" not in r.told, (r.page, r.told[-200:]))
            C.g.close()
        C = game("x_boar", pack=(("boar_meat", 1), ("boar_meat", 1)))
        c = C.ws.player.character
        first, second = c.inventory
        second.origin = "boar"
        C.store.save_player(C.ws.player)
        hb = code(C, f"pack:{second.uid}")
        run(C, "I eat my boar meat.", {"uses": [hb], "changes": [mark(hb, "spent")]})
        left = [(i.uid, i.quantity) for i in C.ws.player.character.inventory if i.good == "boar_meat"]
        C.g.close()
        C = game("x_boar_typed", pack=(("boar_meat", 1), ("boar_meat", 1)))
        c = C.ws.player.character
        a, b = c.inventory
        b.origin = "boar"
        C.store.save_player(C.ws.player)
        step = ActionIntent(kind="use", item="boar meat", summary="use my boar meat")
        C.ws.plan_now, C.ws.step = [step], step
        with C.ws.operation("action:use", "use my boar meat"):
            C.ws.on_use(step, "use my boar meat")
        typed = [(i.uid, i.quantity) for i in C.ws.player.character.inventory if i.good == "boar_meat"]
        check("two lots of one good, the second's code marked spent: the use path eats by name, the same lot a typed 'use my boar meat' "
              "eats (B5, named)", len(left) == 1 and len(typed) == 1 and [q for _, q in left] == [1]
              and (left[0][0] == second.uid) == (typed[0][0] == b.uid), (left, typed, first.uid, second.uid))
        C.g.close()


def handed_whole_step():
    """A handed use through the scene's whole step: its five minutes, its beats told, its finished clause recorded."""
    with keyed(True, True):
        C = game("w_draught", hurt=True)
        ws = C.ws
        seen = []
        real = ws.on_use

        def on_use(intent, text):
            seen.append((intent.kind, intent.item, intent.target, intent.summary, text))
            ws.pending_beats.append("A gull cries over the square.")
            return real(intent, text)
        hd = h(C, "healing_draught")
        r = run(C, "I pour my healing draught over the wound.", {"uses": [hd], "changes": [mark(hd, "spent")]}, via_step=True, on_use=on_use)
        check("a handed use through the whole step: the use path is handed the good by its name, the step's own words, no one named",
              seen == [("use", "healing draught", "", "I pour my healing draught over the wound", "I pour my healing draught over the wound")],
              seen)
        check("...healed, the step's five minutes, its beats told and its finished clause recorded", r.health[1] > r.health[0] and r.minutes == 5
              and "A gull cries over the square." in r.told and r.did and not r.unsettled, (r.health, r.minutes, r.did, r.told[-300:]))
        C.g.close()
        for tag, who, about in (("here", "mara897", "mara897"), ("away", "nobody897", "s1.1")):
            C = game("w_situation_" + tag)
            ws = C.ws
            mara = NPC(id="mara897", name="Mara Quill", people="human", role="herbalist", location="trading_square", traits=[], trust=50)
            C.store.save_npc(mara)
            ws.present = [*ws.present, mara]
            hd = h(C, "healing_draught")
            T = targets.targets_for(ws, ws.acting)
            T.rows += [targets.Target("s1", "situation", "th897", "Trouble at the square"),
                       targets.Target("s1.1", "person", "th897#0", "a traveller, cut on the leg", who=who)]
            seen = []
            text = "I pour my healing draught over her leg."
            about = code(C, about) if about == "mara897" else about                  # her p row (p2: Wren is p1)
            r_ = ActRuling.model_validate({**BASE, "uses": [hd], "changes": [mark(hd, "spent", about=about)]}, context=act.context(ws, T))
            turned = [ch.about for ch in act.validate(ws, ws.acting, T, r_).ruling.changes]
            step = ActionIntent(kind="other", summary=text.rstrip("."))
            ws.plan_now, ws.step = [step], step
            k = len(shown)
            with patch.object(ws, "on_use", lambda intent, t: seen.append(intent.target)):
                with ws.operation("action:other", text):
                    act.decide(ws, ws.acting, T, r_, True, text.rstrip("."), text)
            page = [t_ for kind, t_ in shown[k:] if kind != "narrate"]
            if tag == "here":
                check("a draught poured on a situation's person here (her p row, not p1's): the chain turns the mark's code into her part "
                      "s1.1, and the use path is handed the part row's `who`", about.startswith("p") and about != "p1"
                      and turned == ["s1.1"] and seen == ["mara897"], (about, turned, seen))
            else:
                check("...a situation's part whose person is not here, named on the mark: nothing handed, refused with held_kept, the "
                      "draught kept", seen == [] and one_of(kept_line("healing draught"), page) and quantity(ws, "healing_draught") == 1,
                      (seen, page))
            C.g.close()


def recipients():
    """(f897) The review's M1: a spent mark that names someone or something the use path cannot take (a part, a thing lying here, a
    held thing, a companion who is no permanent hire) hands nothing: refused with held_kept, the draught kept, no one healed. Found on
    a draught poured over a gate; held on four other kinds of recipient."""
    with keyed(True, True):
        for tag, words, at in (("gate", "the yard gate", lambda C: code(C, C.gate.ref)),
                               ("plank", "the plank", lambda C: code(C, C.plank.ref)),
                               ("sword", "my sword", lambda C: code(C, f"worn:{C.sword.uid}")),
                               ("dara", "Dara's gash", lambda C: "c1")):
            C = game("m1_" + tag, hurt=True, party=(DARA,) if tag == "dara" else ())
            hd = h(C, "healing_draught")
            text = f"I pour my healing draught over {words}."
            r = run(C, text, {"uses": [hd], "changes": [mark(hd, "spent", about=at(C))]})
            dara = next((m.get("hp_frac") for m in C.ws.player.party if m.get("id") == "h898"), None)
            check(f"both on, {text!r} (spent, `about` {tag}'s code): the use path cannot take it, so nothing is handed: refused with "
                  "held_kept, the draught kept, the player's health unchanged" + (", Dara's too" if tag == "dara" else ""),
                  refused_kept(r, "healing draught") and r.health[0] == r.health[1] and dara in (None, 0.5), (r.page, r.health, dara))
            C.g.close()


def roads_and_waiting():
    from engine import road_relief, road_rescue
    with keyed(True, True):
        C = game("r_option")
        ws = C.ws
        T = targets.targets_for(ws, ws.acting)
        hr = h(C, "rope")
        road = {"id": "attempt_aid", "holder": "wren894", "stop": "trading_square", "need": "A cart wheel is stuck in the rut.",
                "condition": "", "helped": False}
        r_ = ActRuling.model_validate({**BASE, "uses": [hr], "changes": [mark(hr, "given")]}, context=act.context(ws, T))
        text = "I tie my rope to the cart and leave it for them."
        step = ActionIntent(kind="other", summary=text.rstrip("."), road_option="attempt_aid")
        ws.plan_now, ws.step = [step], step
        m0, k = ws.minutes, len(shown)
        ledger.begin()
        with patch.object(road_rescue, "option", lambda *a, **kw: road), patch.object(road_relief, "granted", lambda *a, **kw: True):
            with ws.operation("action:other", text):
                degree = act.decide(ws, ws.acting, T, r_, True, text.rstrip("."), text, road=road)
        page = [t for kind, t in shown[k:] if kind != "narrate"]
        check("a mark in a road option: refused, returns '' (the road spends nothing), no minute, the rope kept", degree == "" and ws.minutes == m0
              and one_of(kept_line("rope"), page) and quantity(ws, "rope") == 2, (degree, ws.minutes - m0, page))
        C.g.close()
        C = game("r_stop")
        ws = C.ws
        hazard = {"label": "a fallen tree", "dealt": False, "behind": ""}
        ws.player.road = {"id": "trading_square", "hazard": hazard}
        C.store.save_player(ws.player)
        hr = h(C, "rope")
        r = run(C, "I tie my rope round the fallen tree and leave it there.", {"uses": [hr], "changes": [mark(hr, "given")]}, via_step=True)
        check("a mark at a road stop through the whole step: refused, the hazard not dealt, no minute", refused_kept(r, "rope")
              and not (ws.player.road or {}).get("hazard", {}).get("dealt") and r.minutes == 0, (r.page, ws.player.road, r.minutes))
        ws.player.road = None
        C.g.close()
        C = game("r_stop_use", hurt=True)
        ws = C.ws
        ws.player.road = {"id": "trading_square", "hazard": {"label": "a fallen tree", "dealt": False, "behind": ""}}
        C.store.save_player(ws.player)
        hd = h(C, "healing_draught")
        r = run(C, "I pour my healing draught over the gash.", {"uses": [hd], "changes": [mark(hd, "spent")]}, via_step=True)
        check("a handed use at a road stop: the draught used, the hazard not dealt by it, as a typed use never deals it",
              r.health[1] > r.health[0] and r.personal and not (ws.player.road or {}).get("hazard", {}).get("dealt"),
              (r.page, ws.player.road, r.personal))
        ws.player.road = None
        C.g.close()
        C = game("r_full_minutes")
        hd = h(C, "healing_draught")
        r = run(C, "I pour my healing draught over the wound.", {"uses": [hd], "changes": [mark(hd, "spent")]}, via_step=True)
        check("a hand-off the use path refuses (full health): f890's line, no minute spent (Q24), the draught kept",
              one_of(lines_of("use_does_nothing", "healing draught"), r.page) and r.minutes == 0 and quantity(C.ws, "healing_draught") == 1,
              (r.page, r.minutes))
        C.g.close()
        for tag, good_mark, hurt in (("spent", "spent", True), ("refused", "altered", False)):
            C = game("r_taken_" + tag, hurt=hurt)
            ws = C.ws
            text, said = "I dab my healing draught on the cut.", "dab my healing draught on the cut"
            step = ActionIntent(kind="other", summary=said)
            ws.plan_now, ws.step = [step], step
            with ws.operation("action:other", text):
                act.wait(ws, ws.acting, said, text)
            hd = h(C, "healing_draught")
            stub.act_ruling = {**BASE, "uses": [hd], "changes": [mark(hd, good_mark)]}
            ws.step = None
            k, was = len(shown), ws.player.character.health
            fault = tried(lambda: _take_up(ws))
            page = [t for kind, t in shown[k:] if kind != "narrate"]
            if tag == "spent":
                check("a taken-up act (no step) with a spent mark: handed to the use path, healed, one draught gone, nothing raised",
                      fault is None and quantity(ws, "healing_draught") == 0 and ws.player.character.health > was and not act.waiting(ws, ws.acting),
                      (fault, page))
            else:
                check("a taken-up act (no step) with a refused mark: held_kept, the draught kept, nothing raised", fault is None
                      and one_of(kept_line("healing draught"), page) and quantity(ws, "healing_draught") == 1, (fault, page))
            C.g.close()


def _take_up(ws):
    with ws.operation("act:waiting", "I look around."):
        act.take_up(ws, ws.acting, "I look around.")


def relief():
    from engine import road_relief, road_rescue
    from llm.contracts import OvercomeRuling
    outs = {}
    for keys in ((False, False), (True, True)):
        with keyed(*keys):
            C = game(f"relief_{keys[0]}")
            ws = C.ws
            T = targets.targets_for(ws, ws.acting)
            uses = [code(C, f"worn:{C.sword.uid}")] if keys[0] else []
            road = {"id": "attempt_aid", "holder": "wren894", "stop": "trading_square", "need": "A cart wheel is stuck in the rut.",
                    "condition": "cond894", "helped": False}
            r = OvercomeRuling.model_validate({**BASE, "sense": "cost", "stakes": {"check": "strength", "hard": "fair"}, "fail": "time_lost",
                                               "uses": uses, "remove_condition": "cond894", "works": "The wheel rolls free."},
                                              context=act.context(ws, T))
            removed = []
            text = "I wedge my sword under the wheel and lever it out."
            step = ActionIntent(kind="other", summary=text.rstrip("."))
            ws.plan_now, ws.step = [step], step
            with patch.object(road_rescue, "option", lambda *a, **k: road), patch.object(road_relief, "granted", lambda *a, **k: True), \
                    patch.object(road_rescue, "remove", lambda w, a, cond, t: removed.append(cond) or True), \
                    patch("engine.checks.roll", return_value=("success", 1)):
                with ws.operation("action:other", text):
                    degree = act.decide(ws, ws.acting, T, r, True, text.rstrip("."), text, road=road)
            outs[keys] = (degree, removed, "METHOD ATTEMPTED" in " ".join(C.told), any(one_of(kept_line("copper longsword"), [t]) for _, t in shown[-5:]))
            C.g.close()
    check("c210's relief with both keys on (its changes are empty, so no mark): as with the keys off", outs[(True, True)][:3] == outs[(False, False)][:3]
          == ("success", ["cond894"], True) and not outs[(True, True)][3], outs)


def second_character():
    with keyed(True, True):
        C = game("second")
        ws = C.ws
        other = simlib.stood_beside(ws, "pc2", location=ws.player.location)
        dagger = items.make("dagger")
        other.character.equipment = {"main_hand": dagger}
        other.character.inventory = [inv.make_good("healing_draught", 1)]
        other.character.key_items = []
        hd = code(C, f"worn:{dagger.uid}", "pc2")
        host = (pack_of(ws), worn_of(ws))
        r = run(C, "I scratch a notch into my dagger.", {"uses": [hd], "changes": [mark(hd, "altered", because="skill")]}, actor="pc2")
        check("a second character's mark is on their own things, by their id: refused naming their copper dagger, the host's things as they were",
              one_of(kept_line("copper dagger"), r.page) and r.worn[0] == r.worn[1] and (pack_of(ws), worn_of(ws)) == host, (r.page, r.worn))
        theirs = code(C, f"pack:{other.character.inventory[0].uid}", "pc2")
        T = targets.targets_for(ws, "pc2")
        v = act.validate(ws, "pc2", T, ActRuling.model_validate({**BASE, "uses": [theirs], "changes": [mark(theirs, "spent")]},
                                                               context=act.context(ws, T)))
        from engine import owned_act
        marked = tried(lambda: owned_act.marks(T, v))
        check("...owned_act.handed reads their spent draught from their own pack, by their id (the use path it hands to acts for the "
              "scene's acting character: debt, named)",
              tried(lambda: owned_act.handed(ws, "pc2", T, v, marked)) == [("healing draught", "")], marked)
        del ws.player_of
        C.g.close()


def through_play():
    with keyed(True, True):
        for tag, good, word in (("handed", "trail_ration", "spent"), ("kept", "rope", "given")):
            C = game("play_" + tag, pack=(("trail_ration", 2), ("rope", 2)))
            ws, store = C.ws, C.store
            del ws.narrate
            text = "I eat one of my trail rations." if tag == "handed" else "I tie my rope to the post and leave it."
            said = text.rstrip(".").removeprefix("I ")
            stub.plan = [dict(kind="other", summary=said)]
            hx = h(C, good)
            stub.act_ruling = {**BASE, "uses": [hx], "changes": [mark(hx, word)]}
            k = len(shown)
            rid = "marks897" + tag
            assert store.input_outcomes.reserve(ws.acting, rid, text) == "accepted"
            ws.play(AcceptedInput(text, rid, text))
            stub.plan = [{"kind": "look"}]
            page = [t for kind, t in shown[k:] if kind != "narrate"]
            saved = {i.good: i.quantity for i in store.load_player(ws.acting).character.inventory}
            if tag == "handed":
                check("through ws.play (the ruling asked outside the operation, which runs again): one ration eaten, once",
                      saved.get("trail_ration") == 1 and saved.get("rope") == 2, (saved, page))
            else:
                check("through ws.play: a refused mark shows held_kept and moves nothing", one_of(kept_line("rope"), page)
                      and saved.get("rope") == 2 and saved.get("trail_ration") == 2, (saved, page))
            C.g.close()


# ---------------------------------------------------------------- the data and the startup checks
def data():
    from engine import owned_act
    check("held_kept's lines are the approved three", told.T.get("held_kept") == HELD_KEPT, told.T.get("held_kept"))
    check("the key ships off, in the data file, and the goods a spent mark hands on are food and consumables",
          SHIPPED["held_changes"] is False and "\nheld_changes: false" in (ROOT / "data/rules/act.yaml").read_text(encoding="utf-8")
          and act.A.get("held_spent_kinds") == ["food", "consumable"], (SHIPPED, act.A.get("held_spent_kinds")))
    CH = targets.CH["changes"]
    check("changes.yaml: spent, given and altered land only on held, each with its about", all(
        (CH.get(w) or {}).get("lands_on") == ["held"] and (CH.get(w) or {}).get("about") == ABOUT[w] for w in MARKS),
          {w: CH.get(w) for w in MARKS})
    check("...and no other word has an about", not [w for w, v in CH.items() if w not in MARKS and (v or {}).get("about")])
    check("act.yaml, changes.yaml and told.yaml check clean", act.problems() == [] and targets.problems() == [] and told.problems() == [],
          (act.problems(), targets.problems(), told.problems()))
    for codes, changes, want in ((False, False, []), (True, False, []), (False, True, []), (True, True, MARKS)):
        with keyed(codes, changes):
            got = [w for w in CH if targets.lands_on(w, "held")]
        check(f"held_codes {codes}, held_changes {changes}: the words that land on held are {want or 'none'}", got == want, got)
    check("held_only reads the data: the three, and nothing else", [w for w in CH if tried(lambda w=w: targets.held_only(w)) is True] == MARKS)
    for k, broken in (("held_changes", "yes"), ("held_changes", 1), ("held_spent_kinds", "food"), ("held_spent_kinds", ["food", "gems"]),
                      ("held_spent_kinds", [])):
        with patch.dict(act.A, {k: broken}):
            found = [x for x in act.problems() if k in x]
        check(f"act.yaml {k}: refused at startup when malformed ({broken!r})", bool(found), act.problems())
    with patch.object(owned_act, "SPENT", "eaten"):
        found = [x for x in act.problems() if "eaten" in x]
    check("the word that hands a good to the use path is checked at startup: no held-only change of that name, refused (S6)", bool(found),
          act.problems())
    with patch.dict(act.A, {"held_codes": False, "held_changes": True}):
        found = [x for x in act.problems() if "held_changes" in x]
    check("act.yaml held_changes on with held_codes off: refused at startup (Q52 a)", bool(found), act.problems())
    for k in ("held_changes", "held_spent_kinds"):
        had = act.A.pop(k, None)
        try:
            found = [x for x in act.problems() if k in x]
        finally:
            if had is not None:
                act.A[k] = had
        check(f"act.yaml {k}: refused at startup when missing", bool(found))
    for label, edit, word in (("a change landing on held and on an object", lambda C_: C_["changes"]["spent"].update(lands_on=["held", "object"]), "spent"),
                              ("a held word with no about", lambda C_: C_["changes"]["given"].pop("about"), "given"),
                              ("a change with an about landing elsewhere", lambda C_: C_["changes"]["moved"].update(about="put somewhere"), "moved")):
        C_ = copy.deepcopy(targets.CH)
        edit(C_)
        got = tried(lambda: targets.problems(C_))
        check(f"targets.problems: {label} is refused", isinstance(got, list) and any(word in x for x in got), got)
    C = game("marks_off", people=False)
    with keyed(False, False):
        T = targets.targets_for(C.ws, C.ws.acting)
        v = types.SimpleNamespace(ruling=types.SimpleNamespace(changes=[types.SimpleNamespace(target="o1", becomes="spent")]), dropped=[])
        got = tried(lambda: owned_act.marks(T, v))
        check("owned_act.marks finds nothing with the keys off", got == [], got)
    C.g.close()


# ---------------------------------------------------------------- tools/ruling_eval.py and the window's cases
def evaluation():
    from tools import ruling_eval as R
    path = ROOT / "data" / "replay" / "held_cases.yaml"
    cases = R.load(path)
    words = MARKS + ["none"]
    check("held_cases.yaml: every case says its marks, one of spent, given, altered or none", cases and all(c.get("marks") in words for c in cases),
          [c["line"] for c in cases if c.get("marks") not in words][:3])
    mine = [c for c in cases if c.get("held") not in (None, "place") and "from" not in c]
    place = [c for c in cases if c.get("held") == "place"]
    added = [c for c in cases if c.get("from") == "f897"]
    check("...f894's lines as they were, untagged: 20 meaning the character's thing and 10 the place's, the place's marked none",
          len(mine) == 20 and len(place) == 10 and all(c["marks"] == "none" and "from" not in c for c in place), (len(mine), len(place)))
    per = {w: [c for c in added if c.get("marks") == w] for w in MARKS + ["none"]}
    food = lambda c: c["held"].startswith("pack:") and inv.GOODS[c["held"][5:]].kind in ("food", "consumable")
    check("...the lines f897 added, each tagged `from: f897` and meaning the character's thing: at least three that spend, give and alter "
          "it each, a worn thing and a key item among them, and three that only use a food or consumable of the pack (S1)",
          len(added) == 13 and all(c.get("held") not in (None, "place") for c in added) and all(len(per[w]) >= 3 for w in MARKS)
          and any(c["held"].startswith("worn:") for c in per["given"] + per["altered"])
          and any(c["held"].startswith("key:") for c in per["given"] + per["altered"])
          and len(per["none"]) == 3 and all(food(c) for c in per["none"]), {w: len(v) for w, v in per.items()})
    text = path.read_text(encoding="utf-8")
    check("...marked a draft for the owner to rule, the file well formed, no line repeating a prompt's example, no dash",
          text.count("draft, to be ruled by the owner") >= 2 and R.problems(cases) == [] and not R.taught(cases)
          and not any(d in c["line"] for c in cases for d in (chr(0x2013), chr(0x2014), " - ")), (R.problems(cases)[:3], R.taught(cases)[:3]))
    wrong = [{"line": "x", "at": "trading_square", "expect": "yes", "pack": ["rope"], "held": "pack:rope", "again": ["rope"], "marks": "eaten"},
             {"line": "y", "at": "trading_square", "expect": "yes", "pack": ["rope"], "held": "place", "marks": "given"},
             {"line": "z", "at": "trading_square", "expect": "yes", "carried": ["a stub of chalk"], "held": "hand:a stub of chalk",
              "again": ["chalk"], "marks": "altered"},
             {"line": "w", "at": "trading_square", "expect": "yes", "pack": ["rope"], "held": "pack:rope", "again": ["rope"], "marks": "none",
              "from": "f896"}]
    found = [tried(lambda c=c: R.problems([c])) for c in wrong]
    check("ruling_eval refuses a case file whose marks is no mark word, or marks a place's case or a thing in hand (no o row is ever "
          "marked), or whose `from` is no feature that added lines", all(isinstance(f, list) and any(k in x for x in f)
                                                                       for f, k in zip(found, ("marks", "marks", "marks", "from"))), found)
    sample = [
        {"line": "I eat a trail ration on the step.", "at": "trading_square", "expect": "yes", "pack": ["trail_ration"],
         "held": "pack:trail_ration", "again": ["trail ration"], "marks": "spent",
         "model": {"sense": "yes", "works": "Filling.", "uses": ["@held:ration"],
                   "changes": [{"target": "@held:ration", "becomes": "spent", "because": "goods"}]}},
        {"line": "I scatter my salt on the step.", "at": "trading_square", "expect": "yes", "pack": ["salt"], "held": "pack:salt",
         "again": ["salt"], "marks": "spent",
         "model": {"sense": "yes", "works": "Done.", "changes": [{"target": "@held:salt", "becomes": "spent", "because": "goods"}]}},
        {"line": "I pry the lid off with my sword.", "at": "trading_square", "expect": "yes", "worn": ["longsword"], "held": "worn:longsword",
         "again": ["my sword"], "marks": "none", "model": {"sense": "yes", "works": "It gives.", "uses": ["@held:longsword"]}},
        {"line": "I hone my sword on the step.", "at": "trading_square", "expect": "yes", "worn": ["longsword"], "held": "worn:longsword",
         "again": ["my sword"], "marks": "altered",
         "model": {"sense": "yes", "works": "Keen.", "changes": [{"target": "@held:longsword", "becomes": "altered", "because": "skill"}]}},
        {"line": "I knot my rope round the rail and leave it.", "at": "trading_square", "expect": "yes", "pack": ["rope"], "held": "pack:rope",
         "again": ["rope"], "marks": "given",
         "model": {"sense": "yes", "works": "Tied.", "changes": [{"target": "@held:rope", "becomes": "given", "because": "goods"}]}},
        {"line": "I hold my torch up to check it is dry.", "at": "trading_square", "expect": "yes", "pack": ["torch"], "held": "pack:torch",
         "again": ["torch"], "marks": "none",
         "model": {"sense": "yes", "works": "Dry.", "changes": [{"target": "@held:torch", "becomes": "spent", "because": "goods"}]}},
        {"line": "I chew a trail ration slowly.", "at": "trading_square", "expect": "yes", "pack": ["trail_ration"], "held": "pack:trail_ration",
         "again": ["trail ration"], "marks": "spent",
         "model": {"sense": "cost", "works": "Chewed.", "stakes": {"check": "constitution", "hard": "easy"},
                   "changes": [{"target": "@held:ration", "becomes": "spent", "because": "goods"}]}},
        {"line": "I pull the bell rope.", "at": "trading_square", "expect": "yes", "pack": ["rope"], "held": "place", "marks": "none",
         "model": {"sense": "yes", "works": "It rings.", "changes": [{"target": "@held:rope", "becomes": "given", "because": "goods"}]}},
        {"line": "I hold the letter to the window.", "at": "trading_square", "expect": "yes", "key_items": [LETTER], "held": f"key:{LETTER}",
         "again": ["the letter"], "marks": "none", "model": {"sense": "yes", "works": "The seal shows.", "uses": ["@held:letter"]}},
        {"line": "I light a torch from my pack.", "at": "trading_square", "expect": "yes", "pack": ["torch"], "held": "pack:torch",
         "again": ["torch"], "marks": "spent", "from": "f897",
         "model": {"sense": "yes", "works": "It flares.", "changes": [{"target": "@held:torch", "becomes": "spent", "because": "goods"}]}},
        {"line": "I pull my coat tight.", "at": "trading_square", "expect": "yes", "worn": ["longsword", "padded"], "held": "worn:padded",
         "again": ["my coat"], "marks": "none", "from": "f897",
         "model": {"sense": "yes", "works": "Warmer.", "changes": [{"target": "@held:longsword", "becomes": "altered", "because": "skill"}]}}]
    folder = Path(tempfile.mkdtemp(prefix="own_marks_897_"))
    import yaml
    env = dict(os.environ, MERAVIA_NO_SERVER="1", PYTHONUTF8="1")

    def tool(cases_, *a):
        p = folder / f"held_{len(list(folder.iterdir()))}.yaml"
        p.write_text(yaml.safe_dump(cases_, sort_keys=False), encoding="utf-8")
        return subprocess.run([sys.executable, "tools/ruling_eval.py", "--cases", str(p), *a], cwd=ROOT, env=env, capture_output=True,
                              text=True, stdin=subprocess.DEVNULL, timeout=600)
    on = tool(sample, "--held", "on", "--held-changes", "on")
    held = ("held: of 8 lines meaning the character's thing, used by its code 2, made again 0, neither 0, handed 2 (the use path carried "
            "out 1, refused 1), kept 4, lost 0; of 1 meaning the place's, taken for the character's 1, lost 0")
    added = ("held, the lines f897 added: of 2 lines meaning the character's thing, used by its code 0, made again 0, neither 0, handed 1 "
             "(the use path carried out 0, refused 1), kept 1, lost 0; of 0 meaning the place's, taken for the character's 0, lost 0")
    marks = ("marks: spent marked 4 of 4, handed 2 of 3 (carried out 1); given marked 1 of 1; altered marked 1 of 1; use only marked "
             "wrongly 2 of 4, used up wrongly 1 of 1 (carried out 0); refused only for a check beside a spent mark 1")
    check("ruling_eval --held on --held-changes on, offline on held cases with marks: handed (the use path's own outcome apart: a ration "
          "eaten, a torch refused), kept and used counted as the engine would do", held in on.stdout, (on.returncode, on.stdout[-1500:],
                                                                                                    on.stderr[-600:]))
    check("...f894's lines (Q48's bar) counted apart from the lines f897 added (`from: f897`)", added in on.stdout, on.stdout[-900:])
    check("...and the marks counts per word: marked right, handed, a use-only line with any held thing marked counted marked wrongly (the "
          "coat's line, the sword marked), used up wrongly, refused only for a check", marks in on.stdout, on.stdout[-900:])
    row = lambda line, tail: any(line in x and tail in x for x in on.stdout.splitlines())
    check("...each case's row says what the engine would do and the marks it read", row("I eat a trail ration", "held handed")
          and row("I hone my sword", "held kept; marked: altered") and row("I pry the lid", "held used") and row("I pull the bell rope", "held taken"),
          on.stdout[-1500:])
    alone = tool([c for c in sample if "changes" not in c["model"]], "--held", "on")
    check("...with held_changes off the held line is f894's, no handed or kept, no marks line",
          "held: of 2 lines meaning the character's thing, used by its code 2, made again 0, neither 0, lost 0;" in alone.stdout
          and "marks:" not in alone.stdout, (alone.stdout[-600:], alone.stderr[-400:]))
    need = tool(sample[:1], "--held-changes", "on")
    need2 = tool(sample[:1], "--held", "off", "--held-changes", "on")
    check("--held-changes needs --held (on, for it on): refused, exit 2", need.returncode == 2 and need2.returncode == 2
          and "--held-changes" in need.stderr, (need.returncode, need2.returncode, need.stderr[-300:]))
    plain = [{"line": "I hone my blade on the step.", "at": "trading_square", "expect": "yes", "worn": ["longsword"],
              "model": {"sense": "yes", "works": "Keen.", "changes": [{"target": "@held:longsword", "becomes": "altered", "because": "skill"}]}}]
    no = tool(plain, "--held", "on", "--held-changes", "on")
    check("a refusal by marks is counted a no: a false rejection on a ruling case", "new: 0 of 1 right; false acceptances 0, false rejections 1"
          in no.stdout, (no.stdout[-500:], no.stderr[-400:]))
    shutil.rmtree(folder, ignore_errors=True)


for name, fn in (("frozen", frozen), ("think_ab_scoring", think_ab_scoring), ("both_on", both_on), ("table", table),
                 ("review_cases", review_cases), ("handed_whole_step", handed_whole_step), ("recipients", recipients),
                 ("roads_and_waiting", roads_and_waiting),
                 ("relief", relief), ("second_character", second_character), ("through_play", through_play), ("data", data),
                 ("evaluation", evaluation)):
    case(name, fn)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
