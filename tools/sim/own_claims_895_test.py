"""(f895) A thing the player says is theirs and does not hold is never made lying at the place (docs/design/77 "f895 alone", fifth
draft, approved by the owner on 2026-12-09 with Q57 (a), Q58 (a), Q59's three lines, Q60's bar and Q61 (a)). An improvised act's need
for a thing the character says they have ("I take the waterskin from my pack") was made new, lying at the place, whether they had it or
not. Behind a key (act.yaml own_claims, needing held_codes, shipped off) the ruling says a need is the character's own by one more kind,
"own", offered only where TARGETS show their things by code. The engine reads the need's name against what they hold and the game's own
lists, never its `where`: a thing they hold is used, as f894 uses one; one the lists name (the kit, a good, a raw material, a piece of
gear, a heavy thing) is refused before the deadly warning, no minute spent; the purse and the pack are used; coin goes to f893; anything
else the game does not track is made in their own hands.
Held here, each case alone in a fresh game, the keys switched in act.A as own_marks_897 switches its two:
- key off (absent, and false), with held_codes off, on, and on with held_changes: the instructions, the message, the grammar and the
  validation context of a plain and a scoped ask for two lines, the kept key and the targets, byte for byte the freeze taken on 93bd968
  before any f895 line was written, and Ruling.model_json_schema() (the road's pressing-on grammar); a ruling with a need of kind "own"
  fails validation
- key on, held_codes on: kind "own" offered where TARGETS hold an h row (the context, the grammar's need kind, the SYSTEM variant with its
  needs sentence and today's examples of a verdict), the message as with held_codes alone; c209's scoped scene (no h row) asked as with
  held_codes alone; ruled_key's "|own"; own_claims on with held_codes off refused at startup
- the sorting of a claim (owned_act.claim) on the rehearsal's 209 names for its three characters, against its output, and the made
  thing's tags from its name alone
- every row of the plan's table with a stubbed ruling, through ws.on_other as carried_706 drives it: the page, the narrator's words,
  what was made and where, the pack, the hands, the place's things and marks
- the made thing; bare(); a second character; the order (before the deadly warning, no minute, f897's marks first); kept rulings; f839;
  f893; one line through ws.play (the ruling asked outside the operation, which runs again)
- the build review's fixes: a made thing and a refusal keep the need's own capitals (M1); a claim counted made lying here only by the
  case's own names (M2); a rolled act whose fail breaks, with an own need and nothing lying here to bear it, fails as time lost (S1);
  the coin test reads the head word ("my purse strings" is no coin: S2); "couple of" taken off by bare(), never a measure of objects.yaml
  (N2)
- data: the keys and lists checked at startup, couple, other_starts, hands_full's three lines, held_cases.yaml's f895 cases
- tools/ruling_eval.py offline with --own; tools/think_ab.py scores a key-on ruling of kind "own" by the kinds its request was offered
Run: python tools/sim/own_claims_895_test.py"""
import hashlib
import json
from contextlib import nullcontext
import os
import re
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
from engine import act, body, checks, entities, features, inventory as inv, items, ledger, objects, owned_act, pulse, targets, told
from llm.contracts import ActionIntent, ActRuling, Ruling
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


KEYS = ("held_codes", "held_changes", "own_claims")
SHIPPED = {k: act.A.get(k, "absent") for k in KEYS}


class keyed:
    """act.yaml's held_codes, held_changes and own_claims set for a block (None: taken out), and put back as they were."""
    def __init__(self, codes, changes, own):
        self.want = {"held_codes": codes, "held_changes": changes, "own_claims": own}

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


ON = (True, False, True)                              # held_codes on, held_changes off, own_claims on
FOUR = ["feature", "person", "thing", "way"]
LACKS = ["You've got no {thing} with you.", "You look through your things. No {thing}.", "No {thing} on you."]
HELD_USED = ["Your {thing} comes in handy.", "You put your {thing} to work.", "You turn to your {thing}."]
HELD_KEPT = ["No, you'd rather keep your {thing}.", "You'd sooner keep your {thing}.", "You leave your {thing} alone."]
HANDS_FULL = ["Your hands are full.", "You've got your hands full already.", "You'd need a free hand for that."]   # (f895) Q59
COIN_USED = ["You fish a coin out of your purse.", "You fish out a coin.", "You take a coin from your purse."]
COIN_BOUGHT = ["Pay first, then try that.", "That costs coin. Hand it over first.", "Not without paying. Give the coin first."]
BASE = {"sense": "yes", "why": "simple", "uses": [], "requires": [], "changes": [], "needs": [], "fail": "noticed", "works": "It is done."}
LETTER = "Sealed letter to Orenna"
# (f895) the plan's needs sentence for the SYSTEM variant, its KIT names in
SENTENCE = ('A thing they have is never a need: name its code in uses. A thing they say they have on them that TARGETS do not show is a '
            'need of kind "own", by its own name, and the game looks for it (one of the KIT (rope, torch, candles, bandage, lamp oil) '
            'among them); any other small thing (a stick of charcoal, a scrap of cloth) with where it comes from (from the cold hearth).')


def own(name, what="", where=""):
    return {"kind": "own", "name": name, "what": what or name, "where": where}


def thing(name, what="", where=""):
    return {"kind": "thing", "name": name, "what": what or name, "where": where}


def mark(code, word, **kw):
    return {"target": code, "becomes": word, "because": "goods", **kw}


def lines(kind_lines, thing_):
    return [x.format(thing=thing_) for x in kind_lines]


def one_of(options, page):
    return any(x in page for x in options)


def sha(x):
    return hashlib.sha256(x.encode("utf-8")).hexdigest()


def game(name, *, worn=None, pack=(), keys=(), hand=(), people=False, coins=None):
    """A fresh game at the trading square: the warrior's copper longsword in the main hand (or `worn`, slot to base), `pack` goods,
    `keys` key items by name, `hand` things in hand; with `people` a guard here and the yard gate."""
    g = simlib.campaign("own_claims_895_" + name, seed=3, location="trading_square")
    ws, store = g.scene, g.store
    ws.enter("trading_square")
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    simlib.notes_seen(ws)
    c = ws.player.character
    sword = c.equipment["main_hand"]
    if worn is not None:
        c.equipment = {slot: (sword if base == "sword" else items.make(base)) for slot, base in worn.items()}
    c.inventory = [inv.make_good(gid, q) for gid, q in pack]
    c.key_items = [KeyItem(id=re.sub(r"[^a-z]+", "_", k.lower()).strip("_"), name=k) for k in keys]
    if coins is not None:
        c.coins = coins
    store.save_player(ws.player)
    C = types.SimpleNamespace(g=g, ws=ws, store=store, told=[], sword=sword, gate=None, guard=None)
    with ws.operation("setup", "things"):
        for x in hand:
            e = objects.make(store, "trading_square", x, minute=ws.minutes)
            assert not objects.take(store, e, ws.acting, ws.minutes), x
        if people:
            C.gate = features.register(ws, "trading_square", "the yard gate", "gate", "a wooden yard gate", "known", "test")
    if people:
        C.guard = NPC(id="wren895", name="Wren Hollis", people="human", role="guard", location="trading_square", traits=[], trust=50)
        store.save_npc(C.guard)
        ws.present = [*ws.present, C.guard]
    ws.narrate = lambda event, text="": C.told.append(str(event))
    return C


def pack_of(ws, who=None):
    return [(i.name, i.quantity) for i in ws.player_of(who or ws.acting).character.inventory]


def worn_of(ws, who=None):
    return {s: i.name for s, i in ws.player_of(who or ws.acting).character.equipment.items()}


def hand_of(store, who):
    return sorted(e.name for e in objects.carried(store, who))


def run(C, text, ruling, *, said=None, actor=None, roll=None, via_step=False, feat=None, earlier=None):
    """One line's other step in its own operation, through ws.on_other as carried_706 drives it (or, via_step, through the scene's whole
    step: its minutes and its finished clause). What it returns: the page, the narrator's words, the things newly lying here, the turn's
    made rows, the pack, the gear and the hands before and after, the coins, the place's marks, the act rulings asked, the dice drawn,
    the minutes, the step's flags, the turn's rows and the operation's transfers. `earlier(ws)`: rows of the line's earlier steps."""
    ws, store = C.ws, C.store
    stub.act_ruling = {**BASE, **ruling}
    said = said or text.rstrip(".")
    step = ActionIntent(kind="other", summary=said)
    ws.plan_now, ws.step, ws.halted = [step], step, False
    who = actor or ws.acting
    place = ws.player_of(who).location
    before = {o.ref for o in objects.here(store, place, ws.minutes)}
    marks0 = list(store.load_place(place).marks)
    was = (pack_of(ws, who), worn_of(ws, who), hand_of(store, who), ws.player_of(who).character.coins)
    host = (pack_of(ws), worn_of(ws), hand_of(store, ws.acting))
    asked = stub.calls.get("ActRuling", 0)
    k, t0, m0 = len(shown), len(C.told), ws.minutes
    dice = []
    real_roll = checks.roll

    def rolled(*a, **kw):
        dice.append(1)
        return (roll, 1) if roll else real_roll(*a, **kw)
    ledger.begin()
    with patch("engine.checks.roll", rolled), (patch.object(body, "reading", lambda *a, **kw: feat) if feat else nullcontext()):
        with ws.operation("action:other", text) as op:
            if earlier:
                earlier(ws)
            if actor:
                act.act(ws, actor, said, text)
            elif via_step:
                ws.run_step(0, [step], text)
            else:
                ws.on_other(step, text)
    turn = ledger.this_turn()
    now = sorted(o.name for o in objects.here(store, place, ws.minutes) if o.ref not in before)
    return types.SimpleNamespace(
        page=[t for kind, t in shown[k:] if kind != "narrate"], told=" ".join(C.told[t0:]), lying=now,
        made_rows=[r for r in turn if r.get("kind") == "made"], pack=(was[0], pack_of(ws, who)), worn=(was[1], worn_of(ws, who)),
        hand=(was[2], hand_of(store, who)), coins=(was[3], ws.player_of(who).character.coins), host=(host, (pack_of(ws), worn_of(ws),
                                                                                                         hand_of(store, ws.acting))),
        marks=(marks0, list(store.load_place(place).marks)), asked=stub.calls.get("ActRuling", 0) - asked, dice=len(dice),
        minutes=ws.minutes - m0, unsettled=getattr(step, "_improv_unsettled", False), rows=turn,
        refused=[r for r in turn if r.get("kind") == "refused"], transfers=list(getattr(op, "transfers", []) or []),
        state=getattr(op, "state", ""))


def untouched(r):
    return not r.lying and not r.made_rows and r.pack[0] == r.pack[1] and r.worn[0] == r.worn[1] and r.hand[0] == r.hand[1]


def refused_lacking(r, thing_):
    """Refused with a lacks_good line naming the thing, nothing made, used or moved, no die drawn, the narrator told nothing worked."""
    return (one_of(lines(LACKS, thing_), r.page) and untouched(r) and len(r.refused) == 1 and r.dice == 0 and "WORKS" not in r.told
            and "THE WORLD NOW HOLDS" not in r.told)


def made_in_hand(r, name):
    """Made in the character's own hands: one more thing carried, of that name, nothing new lying here, the narrator told the world now
    holds it, in their hands, and nothing refused."""
    return (r.hand[1].count(name) == r.hand[0].count(name) + 1 and not r.lying and not r.refused and "THE WORLD NOW HOLDS" in r.told
            and f"{name}" in r.told and "(in your hands)" in r.told and r.pack[0] == r.pack[1] and r.worn[0] == r.worn[1])


def used_as(r, thing_):
    """Used as a thing they hold: a held_used line naming it, nothing made, refused or moved."""
    return one_of(lines(HELD_USED, thing_), r.page) and untouched(r) and not r.refused


def sorted_as(ws, who, name):
    """owned_act.claim's answer for a name, as the rehearsal printed it: u:<store>:<the held thing's name>, purse, pack, coin,
    r:<list>:<the {thing} of the refusal>, c:<the name made in hand>:<its tags>."""
    c = owned_act.claim(ws, who, name)
    if c.how == "held":
        return f"u:{c.kind}:{c.name}"
    if c.how in ("purse", "pack", "coin"):
        return c.how
    if c.how == "refused":
        return f"r:{c.kind}:{c.name}"
    if c.how == "carry":
        return f"c:{c.name}:{','.join(sorted(objects.held_tags(c.name)))}"
    return f"?{c}"


# ---------------------------------------------------------------- the key off: byte for byte as before f895
# (f895) the freeze taken on 2026-12-09 from 93bd968, before any f895 line was written (scratch f895/freeze895.py's hashes.json): sha256
# of what act.ask sends for a fixed game (instructions, message, the grammar of the class shape() returns, the validation context), the
# kept key and the targets, with held_codes off, on, and on with held_changes, and Ruling.model_json_schema()
FREEZE = {
    'Ruling_schema': 'a12097a113d2496cdef81d58b86e78345ac1665e0b8fd26a7377a58fe99d5ba2',
    'held0_changes0.targets': ['f1 the yard gate: a wooden yard gate', 'o1 the chipped cup', 'o2 the brass spyglass (carried by you)',
                               "r1 the King's Pass, to Ironvein", "r2 the King's Road, to Willowmead",
                               'r3 the Old Quarry Road, to Greyhollow', 'r4 the Red Road, to Redstone', 'r5 the Salt Road, to Kelpmoor'],
    'held0_changes0.plain.system': '47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3',
    'held0_changes0.plain.message': 'e82c4e27bfc9199364210b3862b14a035ebb78a6f9400d34290c65dff95bf7cb',
    'held0_changes0.plain.schema': '5230804a63baf6c0b0bc3e1f12cbaa427eef8059b0554e031ef99e804ab15480',
    'held0_changes0.plain.context': 'c6cc75c8c551598dfba6f1b46a6ea756ce2c6506dd21d260367bb4b5608dd479',
    'held0_changes0.plain.ruled_key': 'use healing draught clean wound',
    'held0_changes0.plain_scoped.system': '47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3',
    'held0_changes0.plain_scoped.message': '371b8e16a02329eb015b49fe73926e06ec8b586c5a16e356e2abfb500bbc8756',
    'held0_changes0.plain_scoped.schema': '5230804a63baf6c0b0bc3e1f12cbaa427eef8059b0554e031ef99e804ab15480',
    'held0_changes0.plain_scoped.context': 'c6cc75c8c551598dfba6f1b46a6ea756ce2c6506dd21d260367bb4b5608dd479',
    'held0_changes0.plain_scoped.ruled_key': 'use healing draught clean wound',
    'held0_changes0.chalk.system': '47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3',
    'held0_changes0.chalk.message': '69c3d54dc5fb6cd3356e727e4024184438f8ac63dc65a80b55ddddc187567d71',
    'held0_changes0.chalk.schema': '5230804a63baf6c0b0bc3e1f12cbaa427eef8059b0554e031ef99e804ab15480',
    'held0_changes0.chalk.context': 'c6cc75c8c551598dfba6f1b46a6ea756ce2c6506dd21d260367bb4b5608dd479',
    'held0_changes0.chalk.ruled_key': 'mark door with chalk',
    'held0_changes0.chalk_scoped.system': '47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3',
    'held0_changes0.chalk_scoped.message': 'd10b50a26c1fd87654edcfb1549bd387c73f81087baeb9af344d59523998f5e1',
    'held0_changes0.chalk_scoped.schema': '5230804a63baf6c0b0bc3e1f12cbaa427eef8059b0554e031ef99e804ab15480',
    'held0_changes0.chalk_scoped.context': 'c6cc75c8c551598dfba6f1b46a6ea756ce2c6506dd21d260367bb4b5608dd479',
    'held0_changes0.chalk_scoped.ruled_key': 'mark door with chalk',
    'held1_changes0.targets': ['f1 the yard gate: a wooden yard gate', 'o1 the chipped cup', 'o2 the brass spyglass (carried by you)',
                               'h1 copper longsword (worn: main hand)', 'h2 healing draught (in your pack)',
                               'h3 rope (in your pack, 2 of them)', 'h4 salt (in your pack)', 'h5 torch (in your pack)',
                               'h6 Sealed letter to Orenna (yours)', 'h7 an iron key (yours)', "r1 the King's Pass, to Ironvein",
                               "r2 the King's Road, to Willowmead", 'r3 the Old Quarry Road, to Greyhollow', 'r4 the Red Road, to Redstone',
                               'r5 the Salt Road, to Kelpmoor'],
    'held1_changes0.plain.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
    'held1_changes0.plain.message': 'b09158c5867491d2b4635e60e3a0c3a0b9e051dd62678bf9af047ca8ec3d01a8',
    'held1_changes0.plain.schema': '7d7b840bd6a62f26847b45b48954dee7cff95a8a19de54eeae35fd96d68de09f',
    'held1_changes0.plain.context': '7774660d2a869abc96d72718e45847a7b9c35cad795613689303bf8d91431704',
    'held1_changes0.plain.ruled_key': 'use healing draught clean wound|held',
    'held1_changes0.plain_scoped.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
    'held1_changes0.plain_scoped.message': 'ed838ff6465d62407a56858d417e3ff0f8265eb14b8c92d6ac2f0adcdff2646e',
    'held1_changes0.plain_scoped.schema': '7d7b840bd6a62f26847b45b48954dee7cff95a8a19de54eeae35fd96d68de09f',
    'held1_changes0.plain_scoped.context': '7774660d2a869abc96d72718e45847a7b9c35cad795613689303bf8d91431704',
    'held1_changes0.plain_scoped.ruled_key': 'use healing draught clean wound|held',
    'held1_changes0.chalk.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
    'held1_changes0.chalk.message': 'e4f39a3d649a88e219bd705e322e9cec75a272c983bf256044ac5d022ff557c8',
    'held1_changes0.chalk.schema': '7d7b840bd6a62f26847b45b48954dee7cff95a8a19de54eeae35fd96d68de09f',
    'held1_changes0.chalk.context': '7774660d2a869abc96d72718e45847a7b9c35cad795613689303bf8d91431704',
    'held1_changes0.chalk.ruled_key': 'mark door with chalk|held',
    'held1_changes0.chalk_scoped.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
    'held1_changes0.chalk_scoped.message': '7ac4e4dec60eefac86451f9bdb2238bb5ecce276ed1b51599e070952a4117de0',
    'held1_changes0.chalk_scoped.schema': '7d7b840bd6a62f26847b45b48954dee7cff95a8a19de54eeae35fd96d68de09f',
    'held1_changes0.chalk_scoped.context': '7774660d2a869abc96d72718e45847a7b9c35cad795613689303bf8d91431704',
    'held1_changes0.chalk_scoped.ruled_key': 'mark door with chalk|held',
    'held1_changes1.targets': ['f1 the yard gate: a wooden yard gate', 'o1 the chipped cup', 'o2 the brass spyglass (carried by you)',
                               'h1 copper longsword (worn: main hand)', 'h2 healing draught (in your pack)',
                               'h3 rope (in your pack, 2 of them)', 'h4 salt (in your pack)', 'h5 torch (in your pack)',
                               'h6 Sealed letter to Orenna (yours)', 'h7 an iron key (yours)', "r1 the King's Pass, to Ironvein",
                               "r2 the King's Road, to Willowmead", 'r3 the Old Quarry Road, to Greyhollow', 'r4 the Red Road, to Redstone',
                               'r5 the Salt Road, to Kelpmoor'],
    'held1_changes1.plain.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
    'held1_changes1.plain.message': 'e09dc935212813572a8acd0dfe7a805ef802275f0f949a6bf597276c3546a739',
    'held1_changes1.plain.schema': '5e99e4950024947d5c4774a6c4839a23ea034d1046f449df0326c8976a394ed8',
    'held1_changes1.plain.context': 'e31994a81d22afc4363263e8d0252d64b97a44985c4fbeb2d0bc037c81f2863b',
    'held1_changes1.plain.ruled_key': 'use healing draught clean wound|held|marks',
    'held1_changes1.plain_scoped.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
    'held1_changes1.plain_scoped.message': '879926bdbfb2c82dfd32a805b33dc1ba61cb87fb563c4e989085576f3816fca0',
    'held1_changes1.plain_scoped.schema': '5e99e4950024947d5c4774a6c4839a23ea034d1046f449df0326c8976a394ed8',
    'held1_changes1.plain_scoped.context': 'e31994a81d22afc4363263e8d0252d64b97a44985c4fbeb2d0bc037c81f2863b',
    'held1_changes1.plain_scoped.ruled_key': 'use healing draught clean wound|held|marks',
    'held1_changes1.chalk.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
    'held1_changes1.chalk.message': '9ce648c26f7e2559d47874e4a1da2da84f6c52ed9192b8aa79d2e83e97ab1b17',
    'held1_changes1.chalk.schema': '5e99e4950024947d5c4774a6c4839a23ea034d1046f449df0326c8976a394ed8',
    'held1_changes1.chalk.context': 'e31994a81d22afc4363263e8d0252d64b97a44985c4fbeb2d0bc037c81f2863b',
    'held1_changes1.chalk.ruled_key': 'mark door with chalk|held|marks',
    'held1_changes1.chalk_scoped.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
    'held1_changes1.chalk_scoped.message': '4809a57fbd1a9ffadc8393a53efbe2a48fc1fd6223ee42451023c5399e269ff1',
    'held1_changes1.chalk_scoped.schema': '5e99e4950024947d5c4774a6c4839a23ea034d1046f449df0326c8976a394ed8',
    'held1_changes1.chalk_scoped.context': 'e31994a81d22afc4363263e8d0252d64b97a44985c4fbeb2d0bc037c81f2863b',
    'held1_changes1.chalk_scoped.ruled_key': 'mark door with chalk|held|marks',
}
LINES = {"plain": ("use my healing draught to clean the wound", "I use my healing draught to clean the wound."),
         "chalk": ("mark the door with my chalk", "I mark the door with my chalk.")}


def freeze_game():
    """The freeze's own game, made as it was made (seed 3, the trading square, a pack, two key items, a spyglass in hand, a cup lying
    here and the yard gate)."""
    g = simlib.campaign("own_claims_895_freeze", seed=3, location="trading_square")
    ws, store = g.scene, g.store
    ws.enter("trading_square")
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    c = ws.player.character
    for gid, q in {"healing_draught": 1, "rope": 2, "salt": 1, "torch": 1}.items():
        c.inventory.append(inv.make_good(gid, q))
    c.key_items.append(KeyItem(id="letter_orenna", name=LETTER))
    c.key_items.append(KeyItem(id="iron_key", name="an iron key"))
    store.save_player(ws.player)
    e = objects.make(store, ws.player.location, "a brass spyglass", minute=ws.minutes)
    objects.take(store, e, ws.acting, ws.minutes)
    objects.make(store, ws.player.location, "a chipped cup", minute=ws.minutes)
    with ws.operation("setup", "gate"):
        features.register(ws, "trading_square", "the yard gate", "gate", "a wooden yard gate", "known", "test")
    return g


def sent(ws, T, words, text, scoped):
    """What act.ask sends the gateway, as the freeze recorded it (the grammar the class's own, the context sorted); the call refused."""
    from llm.gateway import LLMError
    got = {}

    def fake(task, system, user, schema, *a, **k):
        grammar = schema.model_json_schema() if hasattr(schema, "model_json_schema") else schema
        got.update(system=system, message=user, schema=json.dumps(grammar, sort_keys=True, default=str),
                   context=json.dumps(k.get("validation_context"), sort_keys=True, default=str), raw_context=k.get("validation_context"),
                   grammar=grammar)
        raise LLMError("f895 frozen")
    with patch("llm.gateway.generate", fake):
        out = act.ask(ws, ws.acting, T, words, text, scoped=scoped)
    return out, got


def own_refused(ws, T):
    """A ruling with a need of kind "own", validated as the gateway validates it: the fault, or the ruling."""
    return tried(lambda: ActRuling.model_validate({**BASE, "needs": [own("my waterskin")]}, context=act.context(ws, T)))


def frozen():
    g = freeze_game()
    ws = g.scene
    check("Ruling.model_json_schema() (the road's pressing-on grammar) is byte for byte the freeze's",
          sha(json.dumps(Ruling.model_json_schema(), sort_keys=True, default=str)) == FREEZE["Ruling_schema"])
    for own_key in (None, False):
        for held, changes in ((False, False), (True, False), (True, True)):
            key = f"held{int(held)}_changes{int(changes)}"
            label = f"own_claims {'unset' if own_key is None else 'off'}, {key}"
            with keyed(held, changes, own_key):
                T = targets.targets_for(ws, ws.acting)
                check(f"{label}: the targets are the freeze's", T.lines() == FREEZE[f"{key}.targets"], T.lines())
                for name, (words, text) in LINES.items():
                    for scoped in (False, True):
                        tag = f"{key}.{name}{'_scoped' if scoped else ''}"
                        out, got = sent(ws, T, words, text, scoped)
                        now = {p: sha(got.get(p, "")) for p in ("system", "message", "schema", "context")}
                        want = {p: FREEZE[f"{tag}.{p}"] for p in now}
                        check(f"{label}, {tag}: the instructions, the message, the grammar and the context are byte for byte the freeze's",
                              out is None and now == want, {p: now[p][:12] for p in now if now[p] != want[p]})
                        check(f"{label}, {tag}: the kept key is the freeze's", act.ruled_key(ws, ws.acting, text) == FREEZE[f"{tag}.ruled_key"],
                              act.ruled_key(ws, ws.acting, text))
                got = own_refused(ws, T)
                check(f"{label}: a ruling with a need of kind 'own' fails validation, as an unknown kind does today",
                      isinstance(got, str) and "kind" in got, got)
    with keyed(False, False, True):                  # (f895) own_claims on with held_codes off: no h row, so nothing is offered
        T = targets.targets_for(ws, ws.acting)
        for name, (words, text) in LINES.items():
            out, got = sent(ws, T, words, text, False)
            now = {p: sha(got.get(p, "")) for p in ("system", "message", "schema", "context")}
            check(f"own_claims on with held_codes off (refused at startup), {name}: the request as the key off's, no h row to offer it by",
                  now == {p: FREEZE[f"held0_changes0.{name}.{p}"] for p in now}, now)
    g.close()


# ---------------------------------------------------------------- the key on: what the ruling is offered
def offered():
    g = freeze_game()
    ws = g.scene
    words, text = LINES["chalk"]
    for changes in (False, True):
        key = f"held1_changes{int(changes)}"
        with keyed(True, changes, False):
            T0 = targets.targets_for(ws, ws.acting)
            _, alone = sent(ws, T0, words, text, False)
            bare_T = targets.Targets([t for t in T0.rows if t.kind != "held"])
            _, bare_alone = sent(ws, bare_T, words, text, True)
            key0 = act.ruled_key(ws, ws.acting, text)
        with keyed(True, changes, True):
            T = targets.targets_for(ws, ws.acting)
            _, got = sent(ws, T, words, text, False)
            flat = " ".join(got.get("system", "").split())
            check(f"own on, {key}: the instructions are the f895 variant (act.SYSTEM_OWN), the plan's needs sentence in, the held uses "
                  "sentence kept", got.get("system") == getattr(act, "SYSTEM_OWN", None) and SENTENCE in flat
                  and "they wear, carry or keep: by its code." in flat and "<KIT>" not in flat, flat[flat.find("needs:"):][:700])
            from tools import ruling_eval as R
            check(f"own on, {key}: ...and the same examples of a verdict as today's (f615)",
                  R.examples(got.get("system", "")) == R.examples(act.SYSTEM) and len(R.examples(act.SYSTEM)) == 11)
            check(f"own on, {key}: the message is byte for byte the freeze's (the key adds no line to the request)",
                  sha(got.get("message", "")) == FREEZE[f"{key}.chalk.message"] == sha(alone.get("message", "")))
            ctx, ctx0 = got.get("raw_context") or {}, alone.get("raw_context") or {}
            check(f"own on, {key}: the context names the kinds offered, today's four and own, and is otherwise held_codes alone's",
                  ctx.get("need_kinds") == FOUR + ["own"] and {k: v for k, v in ctx.items() if k != "need_kinds"} == ctx0, ctx.get("need_kinds"))
            gram, gram0 = got.get("grammar") or {}, alone.get("grammar") or {}
            kinds = [b["properties"]["needs"]["items"]["properties"]["kind"]["enum"] for b in gram.get("anyOf", [])[:2]]
            check(f"own on, {key}: the grammar's need kind is the four and own, on a yes and on a no", kinds == [FOUR + ["own"]] * 2, kinds)

            def without_own(s):
                s = json.loads(json.dumps(s))
                for b in s.get("anyOf", [])[:2]:
                    b["properties"]["needs"]["items"]["properties"]["kind"]["enum"] = FOUR
                return s
            check(f"own on, {key}: ...and the grammar is otherwise held_codes alone's", without_own(gram) == gram0)
            check(f"own on, {key}: the kept key carries '|own' after held_codes alone's", act.ruled_key(ws, ws.acting, text) == key0 + "|own",
                  act.ruled_key(ws, ws.acting, text))
            got_ok = tried(lambda: ActRuling.model_validate({**BASE, "needs": [own("my waterskin")]}, context=act.context(ws, T)))
            check(f"own on, {key}: a ruling with a need of kind 'own' validates", not isinstance(got_ok, str)
                  and [n.kind for n in got_ok.needs] == ["own"], got_ok)
            bare_T = targets.Targets([t for t in T.rows if t.kind != "held"])
            _, bare = sent(ws, bare_T, words, text, True)
            check(f"own on, {key}: c209's scoped scene (TARGETS with no h row) is asked as with held_codes alone, nothing of 'own' in it",
                  all(bare.get(p) == bare_alone.get(p) for p in ("system", "message", "schema", "context"))
                  and "need_kinds" not in (bare.get("raw_context") or {}))
            got = own_refused(ws, bare_T)
            check(f"own on, {key}: ...and a ruling of kind 'own' there fails validation", isinstance(got, str) and "kind" in got, got)
    road = tried(lambda: Ruling.model_validate({"sense": "yes", "needs": [own("my waterskin")]}))
    check("the road's pressing-on Ruling keeps its own need kinds and grammar: no 'own' there, key on or off",
          sha(json.dumps(Ruling.model_json_schema(), sort_keys=True, default=str)) == FREEZE["Ruling_schema"] and isinstance(road, str), road)
    with patch.dict(act.A, {"held_codes": False, "own_claims": True}):
        found = [x for x in act.problems() if "own_claims" in x]
    check("act.yaml own_claims on with held_codes off: refused at startup (an own need is offered only where h rows are)", bool(found),
          act.problems())
    g.close()


def think_ab_scoring():
    from tools import think_ab
    g = freeze_game()
    ws = g.scene
    words, text = LINES["chalk"]
    with keyed(*ON):
        T = targets.targets_for(ws, ws.acting)
        _, got = sent(ws, T, words, text, False)
    request = {"messages": [{"role": "system", "content": got.get("system", "")}, {"role": "user", "content": got.get("message", "")}]}
    ruling = json.dumps({"sense": "yes", "works": "A mark.", "needs": [own("my chalk", "a stub of chalk")]})
    got = tried(lambda: think_ab.score("ActRuling", ruling, "{}", request))
    check("think_ab scores a recorded key-on act ruling of kind 'own' as valid: the kinds read from the request it was sent",
          isinstance(got, dict) and got["valid"] is True, got)
    recorded = [r for r in think_ab.recorded_rows(ROOT / "data" / "replay" / "sessions") if r.get("title") == "ActRuling"]
    scores = [tried(lambda r=r: think_ab.score("ActRuling", ruling, "{}", r.get("request"))) for r in recorded]
    check("...and a recorded key-off request's ruling of kind 'own' is scored invalid, as before",
          len(recorded) >= 3 and all(isinstance(s, dict) and s["valid"] is False for s in scores), scores[:1])
    plain = json.dumps({"sense": "yes", "works": "x"})
    check("...a plain yes on a recorded request still scored valid", all(think_ab.score("ActRuling", plain, "{}", r.get("request"))["valid"]
                                                                       for r in recorded))
    g.close()


# ---------------------------------------------------------------- the sorting of a claim: the rehearsal's names, as data
# (f895) the rehearsal's output (scratch f895/rv5/claimed5.py on its names, out.txt), one name a line: the name, then FULL, BARE and ODD
# as sorted_as writes them. FULL: copper longsword, copper chainmail, rawhide boots, wool tome worn; rope, a healing draught, salt, wine
# and a trail ration packed; the sealed letter, the guild badge (rank E), the half-circle coin and the cellar key; a brass spyglass and
# a stub of chalk in hand. BARE: the copper longsword alone. ODD: an ash charm, a rawhide jerkin, a wool tome; rope packed; a rope
# ladder, a sword belt and a brass spyglass in hand. (f895) Three rows moved with the build review, the rest as the rehearsal printed
# them: "a bar of silver" and "my purse strings" are no coin by their head word (S2), "a couple of torches" is the kit's torch (N2).
NAMES = """
my rope|u:pack:rope|r:kit:rope|u:pack:rope
a length of rope|u:pack:rope|r:kit:rope|u:pack:rope
a coil of rope|u:pack:rope|r:kit:rope|u:pack:rope
the bell rope|u:pack:rope|r:good:rope|u:pack:rope
a stub of chalk|u:hand:the stub of chalk|c:stub of chalk:|c:stub of chalk:
my chalk|u:hand:the stub of chalk|c:chalk:|c:chalk:
my waterskin|c:waterskin:|c:waterskin:|c:waterskin:
my cloak|c:cloak:|c:cloak:|c:cloak:
my wool cloak|c:wool cloak:|c:wool cloak:|c:wool cloak:
a pinch of salt|u:pack:salt|r:good:salt|r:good:salt
my lantern|c:lantern:light_source|c:lantern:light_source|c:lantern:light_source
my pipe|c:pipe:|c:pipe:|c:pipe:
my healing draught|u:pack:healing draught|r:good:healing draught|r:good:healing draught
my draught|u:pack:healing draught|r:good:healing draught|r:good:healing draught
my potion|c:potion:|c:potion:|c:potion:
two healing draughts|u:pack:healing draught|r:good:healing draught|r:good:healing draught
my rations|u:pack:trail ration|r:good:trail ration|r:good:trail ration
a trail ration|u:pack:trail ration|r:good:trail ration|r:good:trail ration
my oil|r:good:lamp oil|r:good:lamp oil|r:good:lamp oil
my sword|u:worn:copper longsword|u:worn:copper longsword|r:gear:sword
my trusty sword|u:worn:copper longsword|u:worn:copper longsword|c:trusty sword:
my old sword|u:worn:copper longsword|u:worn:copper longsword|r:gear:old sword
your father's sword|u:worn:copper longsword|u:worn:copper longsword|c:father's sword:
my long sword|u:worn:copper longsword|u:worn:copper longsword|r:gear:long sword
my copper longsword|u:worn:copper longsword|u:worn:copper longsword|r:gear:copper longsword
my blade|u:worn:copper longsword|u:worn:copper longsword|r:gear:blade
my knife|c:knife:sharp|c:knife:sharp|c:knife:sharp
my dagger|r:gear:dagger|r:gear:dagger|r:gear:dagger
my armor|u:worn:copper chainmail|r:gear:armor|u:worn:rawhide jerkin
my chain mail|u:worn:copper chainmail|r:gear:chain mail|r:gear:chain mail
my mail shirt|c:mail shirt:|c:mail shirt:|c:mail shirt:
my boots|u:worn:rawhide boots|c:boots:|c:boots:
my gloves|c:gloves:|c:gloves:|c:gloves:
my shirt|c:shirt:|c:shirt:|c:shirt:
my coat|c:coat:|c:coat:|c:coat:
my clothes|c:clothes:|c:clothes:|c:clothes:
my hood|c:hood:|c:hood:|c:hood:
my shield|c:shield:|c:shield:|c:shield:
my ring|r:gear:ring|r:gear:ring|r:gear:ring
my tome|u:worn:wool tome|r:good:tome|u:worn:wool tome
my spell tome|u:worn:wool tome|r:gear:spell tome|u:worn:wool tome
my spellbook|c:spellbook:|c:spellbook:|c:spellbook:
my book|c:book:|c:book:|c:book:
my letter|u:key:Sealed letter to Orenna|c:letter:|c:letter:
the letter|u:key:Sealed letter to Orenna|c:letter:|c:letter:
my guild badge|u:key:guild badge (rank E)|c:guild badge:|c:guild badge:
my badge|u:key:guild badge (rank E)|c:badge:|c:badge:
my key|u:key:the cellar key|c:key:|c:key:
my iron key|u:key:the cellar key|c:iron key:|c:iron key:
a coin|coin|coin|coin
my last coin|coin|coin|coin
my half-circle coin|u:key:the half-circle coin|coin|coin
my purse|purse|purse|purse
my coin purse|purse|purse|purse
my pouch|c:pouch:|c:pouch:|c:pouch:
his cloak|c:cloak:|c:cloak:|c:cloak:
her dagger|r:gear:dagger|r:gear:dagger|r:gear:dagger
their waterskin|c:waterskin:|c:waterskin:|c:waterskin:
your waterskin|c:waterskin:|c:waterskin:|c:waterskin:
a lump of iron|c:lump of iron:|c:lump of iron:|c:lump of iron:
some iron|r:material:iron|r:material:iron|r:material:iron
a bar of silver|c:bar of silver:|c:bar of silver:|c:bar of silver:
my cloth bag|c:cloth bag:container|c:cloth bag:container|c:cloth bag:container
my wine bottle|c:wine bottle:|c:wine bottle:|c:wine bottle:
my salt pouch|c:salt pouch:|c:salt pouch:|c:salt pouch:
a barrel of ale|r:heavy:barrel of ale|r:heavy:barrel of ale|r:heavy:barrel of ale
my barrel|r:heavy:barrel|r:heavy:barrel|r:heavy:barrel
a wheel of cheese|r:heavy:wheel of cheese|r:heavy:wheel of cheese|r:heavy:wheel of cheese
a door key|u:key:the cellar key|c:door key:|c:door key:
my map|c:map:|c:map:|c:map:
my walking staff|c:walking staff:|c:walking staff:|c:walking staff:
my staff|r:gear:staff|r:gear:staff|r:gear:staff
my oak staff|c:oak staff:|c:oak staff:|c:oak staff:
my bow|r:gear:bow|r:gear:bow|r:gear:bow
my crossbow|r:gear:crossbow|r:gear:crossbow|r:gear:crossbow
my ward|c:ward:|c:ward:|c:ward:
my instrument|c:instrument:|c:instrument:|c:instrument:
my wand|r:gear:wand|r:gear:wand|r:gear:wand
my charm|c:charm:|c:charm:|u:worn:ash charm
my lute|r:gear:lute|r:gear:lute|r:gear:lute
my amulet|r:gear:amulet|r:gear:amulet|r:gear:amulet
my brass spyglass|u:hand:the brass spyglass|c:brass spyglass:|u:hand:the brass spyglass
my spyglass|u:hand:the brass spyglass|c:spyglass:|u:hand:the brass spyglass
my tinderbox|c:tinderbox:|c:tinderbox:|c:tinderbox:
my flint and steel|c:flint and steel:|c:flint and steel:|c:flint and steel:
my whetstone|c:whetstone:|c:whetstone:|c:whetstone:
my log|r:heavy:log|r:heavy:log|r:heavy:log
my bedroll|c:bedroll:|c:bedroll:|c:bedroll:
my scarf|c:scarf:|c:scarf:|c:scarf:
my belt knife|c:belt knife:sharp|c:belt knife:sharp|c:belt knife:sharp
my armour|u:worn:copper chainmail|r:gear:armour|u:worn:rawhide jerkin
my hide|c:hide:|c:hide:|c:hide:
my glass|u:hand:the brass spyglass|c:glass:sharp|u:hand:the brass spyglass
my ring|r:gear:ring|r:gear:ring|r:gear:ring
my rope|u:pack:rope|r:kit:rope|u:pack:rope
my sword|u:worn:copper longsword|u:worn:copper longsword|r:gear:sword
my belt|c:belt:|c:belt:|u:hand:the sword belt
my spellbook|c:spellbook:|c:spellbook:|c:spellbook:
my book|c:book:|c:book:|c:book:
my coin pouch|purse|purse|purse
my money pouch|purse|purse|purse
my iron helm|r:gear:iron helm|r:gear:iron helm|r:gear:iron helm
my iron boots|u:worn:rawhide boots|r:gear:iron boots|r:gear:iron boots
my leather boots|u:worn:rawhide boots|r:gear:leather boots|r:gear:leather boots
my horse|c:horse:|c:horse:|c:horse:
my boat|c:boat:|c:boat:|c:boat:
my ladder|c:ladder:climbable|c:ladder:climbable|u:hand:the rope ladder
my tent|c:tent:|c:tent:|c:tent:
my healing potion|c:healing potion:|c:healing potion:|c:healing potion:
my wool|r:material:wool|r:material:wool|r:material:wool
my leather|c:leather:|c:leather:|c:leather:
a strip of leather|c:strip of leather:|c:strip of leather:|c:strip of leather:
my copper|coin|coin|coin
my steel|r:material:steel|r:material:steel|r:material:steel
my charm|c:charm:|c:charm:|u:worn:ash charm
my staff|r:gear:staff|r:gear:staff|r:gear:staff
my oak staff|c:oak staff:|c:oak staff:|c:oak staff:
my spare rope|u:pack:rope|r:kit:rope|u:pack:rope
my good rope|u:pack:rope|r:kit:rope|u:pack:rope
my last torch|r:good:torch|r:good:torch|r:good:torch
my torches|r:kit:torch|r:kit:torch|r:kit:torch
a couple of torches|r:kit:torch|r:kit:torch|r:kit:torch
some bandages|r:kit:bandage|r:kit:bandage|r:kit:bandage
my lockpicks|c:lockpicks:|c:lockpicks:|c:lockpicks:
my cloak pin|c:cloak pin:|c:cloak pin:|c:cloak pin:
my pack|pack|pack|pack
my backpack|pack|pack|pack
my satchel|pack|pack|pack
my bag|c:bag:container|c:bag:container|c:bag:container
my quiver|c:quiver:|c:quiver:|c:quiver:
my arrows|c:arrows:|c:arrows:|c:arrows:
my rapier|c:rapier:|c:rapier:|c:rapier:
my sling|r:gear:sling|r:gear:sling|r:gear:sling
my stone|c:stone:|c:stone:|c:stone:
a sling stone|c:sling stone:|c:sling stone:|c:sling stone:
my lamp|c:lamp:light_source|c:lamp:light_source|c:lamp:light_source
my candle stub|c:candle stub:|c:candle stub:|c:candle stub:
my salve|c:salve:|c:salve:|c:salve:
my herbs|c:herbs:|c:herbs:|c:herbs:
my silverleaf|r:good:silverleaf|r:good:silverleaf|r:good:silverleaf
my bread|c:bread:|c:bread:|c:bread:
my apple|c:apple:|c:apple:|c:apple:
my waterskin of wine|c:waterskin of wine:|c:waterskin of wine:|c:waterskin of wine:
my wine|u:pack:wine|r:good:wine|r:good:wine
my sleeping draught|c:sleeping draught:|c:sleeping draught:|c:sleeping draught:
my poison draught|c:poison draught:|c:poison draught:|c:poison draught:
my olive oil|c:olive oil:flammable|c:olive oil:flammable|c:olive oil:flammable
my cooking oil|c:cooking oil:flammable|c:cooking oil:flammable|c:cooking oil:flammable
my holy oil|c:holy oil:flammable|c:holy oil:flammable|c:holy oil:flammable
my anointing oil|c:anointing oil:flammable|c:anointing oil:flammable|c:anointing oil:flammable
my hair tonic|c:hair tonic:|c:hair tonic:|c:hair tonic:
my prayer tome|u:worn:wool tome|c:prayer tome:|u:worn:wool tome
my prayer book|c:prayer book:|c:prayer book:|c:prayer book:
my holy book|c:holy book:|c:holy book:|c:holy book:
my leather codex|c:leather codex:|c:leather codex:|c:leather codex:
my pack of cards|c:pack of cards:|c:pack of cards:|c:pack of cards:
my deck of cards|c:deck of cards:|c:deck of cards:|c:deck of cards:
my purse strings|c:purse strings:|c:purse strings:|c:purse strings:
my gold ring|c:gold ring:|c:gold ring:|c:gold ring:
my silver ring|r:gear:silver ring|r:gear:silver ring|r:gear:silver ring
my wooden shield|r:gear:wooden shield|r:gear:wooden shield|r:gear:wooden shield
my copper boots|u:worn:rawhide boots|r:gear:copper boots|r:gear:copper boots
my bone flute|c:bone flute:|c:bone flute:|c:bone flute:
my holy water|c:holy water:|c:holy water:|c:holy water:
my smoked fish|c:smoked fish:|c:smoked fish:|c:smoked fish:
my dried meat|c:dried meat:|c:dried meat:|c:dried meat:
my lantern oil|c:lantern oil:flammable|c:lantern oil:flammable|c:lantern oil:flammable
my spare torch|r:kit:torch|r:kit:torch|r:kit:torch
a burning torch|r:good:torch|r:good:torch|r:good:torch
my old rope|u:pack:rope|r:kit:rope|u:pack:rope
my rope belt|c:rope belt:|c:rope belt:|u:hand:the sword belt
my wine flask|c:wine flask:|c:wine flask:|c:wine flask:
my flask of wine|u:pack:wine|r:good:wine|r:good:wine
my sea salt|u:pack:salt|r:good:salt|r:good:salt
my smelling salts|u:pack:salt|r:good:salt|r:good:salt
my bath salts|u:pack:salt|r:good:salt|r:good:salt
my fishing line|c:fishing line:|c:fishing line:|c:fishing line:
my love potion|c:love potion:|c:love potion:|c:love potion:
my meal|r:good:hearty meal|r:good:hearty meal|r:good:hearty meal
my bone meal|c:bone meal:|c:bone meal:|c:bone meal:
my lucky coin|coin|coin|coin
my coins|coin|coin|coin
my silver|coin|coin|coin
my pocket|c:pocket:|c:pocket:|c:pocket:
my coin pocket|purse|purse|purse
my pocket knife|c:pocket knife:sharp|c:pocket knife:sharp|c:pocket knife:sharp
my pocketknife|c:pocketknife:|c:pocketknife:|c:pocketknife:
my belt pouch|c:belt pouch:|c:belt pouch:|c:belt pouch:
my tobacco pouch|c:tobacco pouch:|c:tobacco pouch:|c:tobacco pouch:
my herb pouch|c:herb pouch:|c:herb pouch:|c:herb pouch:
my map case|c:map case:|c:map case:|c:map case:
my packet of seeds|c:packet of seeds:|c:packet of seeds:|c:packet of seeds:
my backpack straps|c:backpack straps:|c:backpack straps:|c:backpack straps:
my pack horse|c:pack horse:|c:pack horse:|c:pack horse:
my blade oil|c:blade oil:flammable|c:blade oil:flammable|c:blade oil:flammable
my sword oil|c:sword oil:flammable|c:sword oil:flammable|c:sword oil:flammable
my whetstone|c:whetstone:|c:whetstone:|c:whetstone:
my shield strap|c:shield strap:|c:shield strap:|c:shield strap:
my bowstring|c:bowstring:|c:bowstring:|c:bowstring:
my bow and arrows|c:bow and arrows:|c:bow and arrows:|c:bow and arrows:
my iron ration|c:iron ration:|c:iron ration:|c:iron ration:
my iron rations|c:iron rations:|c:iron rations:|c:iron rations:
my steel mirror|c:steel mirror:|c:steel mirror:|c:steel mirror:
my silver mirror|c:silver mirror:|c:silver mirror:|c:silver mirror:
my iron pan|c:iron pan:|c:iron pan:|c:iron pan:
my copper kettle|c:copper kettle:|c:copper kettle:|c:copper kettle:
my ash wand|r:gear:ash wand|r:gear:ash wand|r:gear:ash wand
my yew staff|r:gear:yew staff|r:gear:yew staff|r:gear:yew staff
my oak shield|c:oak shield:|c:oak shield:|c:oak shield:
"""
NAMED = [line.split("|") for line in NAMES.strip().splitlines()]


def rehearsal_game(kind):
    """The rehearsal's three characters, made as its game() made them."""
    g = simlib.campaign("own_claims_895_rv_" + kind, seed=3, location="trading_square")
    ws, store = g.scene, g.store
    ws.enter("trading_square")
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    c = ws.player.character
    hand = ()
    if kind == "full":
        c.equipment = {"main_hand": c.equipment["main_hand"], "body": items.make("chainmail"), "feet": items.make("boots"),
                       "off_hand": items.make("spell_tome")}
        c.inventory = [inv.make_good(x) for x in ("rope", "healing_draught", "salt", "wine", "trail_ration")]
        c.key_items = [KeyItem(id="l", name=LETTER), KeyItem(id="guild_badge", name="guild badge (rank E)"),
                       KeyItem(id="order_coin", name="the half-circle coin"), KeyItem(id="ck", name="the cellar key")]
        hand = ("a brass spyglass", "a stub of chalk")
    elif kind == "odd":
        c.equipment = {"main_hand": items.make("warding_charm"), "body": items.make("leather"), "off_hand": items.make("spell_tome")}
        c.inventory, c.key_items = [inv.make_good("rope")], []
        hand = ("a rope ladder", "a sword belt", "a brass spyglass")
    else:
        c.inventory, c.key_items = [], []
    store.save_player(ws.player)
    if hand:
        with ws.operation("setup", "hand"):
            for x in hand:
                e = objects.make(store, "trading_square", x, minute=ws.minutes)
                assert not objects.take(store, e, ws.acting, ws.minutes)
    return g


def rehearsal():
    gs = {k: rehearsal_game(k) for k in ("full", "bare", "odd")}
    check("the rehearsal's characters wear what its output says they wear",
          {s: i.name for s, i in gs["full"].scene.player.character.equipment.items()} == {"main_hand": "copper longsword",
                                                                                            "body": "copper chainmail", "feet": "rawhide boots",
                                                                                            "off_hand": "wool tome"}
          and {s: i.name for s, i in gs["odd"].scene.player.character.equipment.items()} == {"main_hand": "ash charm",
                                                                                               "body": "rawhide jerkin", "off_hand": "wool tome"})
    wrong, count = [], {}
    for row in NAMED:
        for who, want in zip(("full", "bare", "odd"), row[1:]):
            ws = gs[who].scene
            got = tried(sorted_as, ws, ws.acting, row[0])
            count[want.split(":")[0]] = count.get(want.split(":")[0], 0) + 1
            if got != want:
                wrong.append((row[0], who, want, got))
    check(f"owned_act.claim sorts each of the rehearsal's {len(NAMED)} names for its three characters as the rehearsal did ({len(NAMED) * 3} "
          f"answers: {count})", not wrong, wrong[:10] + [f"{len(wrong)} wrong in all"])
    for g in gs.values():
        g.close()


# ---------------------------------------------------------------- every row of the plan's table, the key on, a stubbed ruling
def table():
    with keyed(*ON):
        C = game("t_chalk", people=True)
        r = run(C, "I mark the door with my chalk.", {"needs": [own("a stub of chalk", "for marking the door")]})
        check("own on, 'I mark the door with my chalk.' (none): made in their hands, the act goes on, nothing lying here",
              made_in_hand(r, "the stub of chalk") and "THE GAME HAS DECIDED" in r.told, (r.page, r.hand, r.lying, r.told[-400:]))
        e = next((x for x in objects.carried(C.store, C.ws.acting) if x.name == "the stub of chalk"), None)
        check("...not heavy for 'door' in what it is for: its tags read from its name alone", e is not None and "heavy" not in e.data["tags"],
              e and e.data)
        check("...the page shows it in their hands", any("the stub of chalk" in x and "(in your hands)" in x for x in r.page), r.page)
        again = run(C, "I mark the door with my chalk.", {"needs": [own("a stub of chalk", "for marking the door")]})
        check("own on, the chalk line again: the stub made last time is in their hands, and used, from the kept ruling",
              again.asked == 0 and used_as(again, "stub of chalk") and again.hand[1].count("the stub of chalk") == 1,
              (again.asked, again.page, again.hand))
        C.g.close()
        for tag, text, name, made in (("waterskin", "I fill my waterskin at the well.", "my waterskin", "the waterskin"),
                                      ("cloak", "I wrap my wool cloak around her.", "my wool cloak", "the wool cloak"),
                                      ("boots", "I pull on my boots.", "my boots", "the boots"),
                                      ("knife", "I draw my knife.", "my knife", "the knife"),
                                      ("potion", "I drink my potion.", "my potion", "the potion"),
                                      ("badge", "I show the guard my guild badge.", "my guild badge", "the guild badge")):
            C = game("t_" + tag)
            r = run(C, text, {"needs": [own(name, f"{name.removeprefix('my ')} of theirs")]})
            check(f"own on, {text!r} (none): made in their hands as {made!r}, never refused", made_in_hand(r, made)
                  and not one_of(lines(LACKS, "wool"), r.page), (r.page, r.hand, r.lying))
            C.g.close()
        for tag, text, name, lacking in (("draught", "I drink my healing draught.", "my healing draught", "healing draught"),
                                         ("length", "I tie a length of rope to the post.", "a length of rope", "rope"),
                                         ("my_draught", "I drink my draught.", "my draught", "healing draught"),
                                         ("oil", "I fill my lamp with my oil.", "my oil", "lamp oil"),
                                         ("dagger", "I draw my dagger.", "my dagger", "dagger"),
                                         ("bow", "I string my bow.", "my bow", "bow"),
                                         ("leather_boots", "I lace my leather boots.", "my leather boots", "leather boots"),
                                         ("helm", "I put on my iron helm.", "my iron helm", "iron helm"),
                                         ("torch", "I light my last torch.", "my last torch", "torch"),
                                         ("torches", "I share a couple of torches.", "a couple of torches", "torch"),
                                         ("barrel", "I roll my barrel to the door.", "my barrel", "barrel"),
                                         ("ale", "I tap a barrel of ale.", "a barrel of ale", "barrel of ale")):
            C = game("t_" + tag)
            r = run(C, text, {"needs": [own(name)]})
            check(f"own on, {text!r} (none): refused, naming {lacking!r}; nothing made", refused_lacking(r, lacking), (r.page, r.hand, r.lying))
            C.g.close()
        C = game("t_ladder", pack=(("rope", 1),), hand=("a rope ladder",))
        r = run(C, "I climb with my rope.", {"needs": [own("my rope")]})
        check("own on, 'I climb with my rope.' (rope in the pack, a rope ladder in hand): used, the pack's rope, never the ladder",
              used_as(r, "rope"), (r.page, r.hand))
        C.g.close()
        for tag, text, name, what in (("pack", "I dig through my pack.", "my pack", "pack"), ("pouch", "I check my money pouch.", "my money pouch", "purse"),
                                      ("purse", "I hide my purse in my boot.", "my purse", "purse"),
                                      ("coin_purse", "I hide my coin purse in my boot.", "my coin purse", "purse")):
            C = game("t_" + tag)
            r = run(C, text, {"needs": [own(name)]})
            check(f"own on, {text!r}: used, the {what} every character has; nothing made, no coin moved", used_as(r, what)
                  and r.coins[0] == r.coins[1], (r.page, r.coins))
            C.g.close()
        C = game("t_shirt", worn={"main_hand": "sword", items.CATALOG["clothes"].slot: "clothes"})
        r = run(C, "I button my shirt.", {"needs": [own("my shirt")]})
        check("own on, 'I button my shirt.' (plain clothes worn): made in their hands, never refused as a chain shirt", made_in_hand(r, "the shirt"),
              (r.page, r.hand))
        C.g.close()
        C = game("t_trusty")
        r = run(C, "I raise my trusty sword.", {"needs": [own("my trusty sword")]})
        check("own on, 'I raise my trusty sword.' (a copper longsword): used, the longsword", used_as(r, "copper longsword"), r.page)
        C.g.close()
        C = game("t_mail", worn={"main_hand": "sword", "body": "chainmail"})
        mail = items.display_name(C.ws.player.character.equipment["body"])
        r = run(C, "I check my chain mail.", {"needs": [own("my chain mail")]})
        check(f"own on, 'I check my chain mail.' ({mail}): used, the chainmail", used_as(r, mail), r.page)
        C.g.close()
        C = game("t_post", pack=(("rope", 1),))
        r = run(C, "I tie my rope to the post.", {"needs": [own("my rope")]})
        check("own on, 'I tie my rope to the post.' (rope in the pack, the code missed): used, 'Your rope comes in handy.' as the plan has it",
              used_as(r, "rope"), r.page)
        C.g.close()
        for tag, text, name, key, plain in (("letter", "I hold up my letter.", "my letter", LETTER, LETTER),
                                            ("badge_held", "I show my guild badge.", "my guild badge", "guild badge (rank E)", "guild badge")):
            C = game("t_" + tag, keys=(key,))
            r = run(C, text, {"needs": [own(name)]})
            check(f"own on, {text!r} (the key item): used, named {plain!r}", used_as(r, plain) and not any("rank" in x for x in r.page), r.page)
            C.g.close()
        C = game("t_full", hand=("a brass spyglass", "a rope ladder", "a sword belt", "a wooden spoon"))
        r = run(C, "I mark the door with my chalk.", {"needs": [own("a stub of chalk", "for marking the door")]}, via_step=True)
        check("own on, 'I mark the door with my chalk.' with four things already in hand: refused, hands_full; nothing made, no minute",
              one_of(HANDS_FULL, r.page) and untouched(r) and len(r.refused) == 1 and r.minutes == 0, (r.page, r.hand, r.minutes))
        C.g.close()
        C = game("t_strings")
        coins = {x: getattr(tried(owned_act.claim, C.ws, C.ws.acting, x), "how", "?") for x in
                 ("a coin", "my last coin", "my coins", "my silver", "my copper", "five silver coins", "my purse strings", "a bar of silver")}
        r = run(C, "I tighten my purse strings.", {"needs": [own("my purse strings")]})
        check("own on, 'I tighten my purse strings.': no coin (its head word is strings, S2): made in their hands, no coin line",
              made_in_hand(r, "the purse strings") and not one_of(COIN_USED, r.page) and r.coins[0] == r.coins[1], (r.page, r.hand))
        check("S2: the coin test reads the head word: a coin, my last coin, my coins, my silver, my copper and five silver coins are coin; "
              "purse strings and a bar of silver are not", coins == {"a coin": "coin", "my last coin": "coin", "my coins": "coin",
                                                                      "my silver": "coin", "my copper": "coin", "five silver coins": "coin",
                                                                      "my purse strings": "carry", "a bar of silver": "carry"}, coins)
        C.g.close()
        C = game("t_flip")
        r = run(C, "I flip my last coin.", {"needs": [own("my last coin")]})
        check("own on, 'I flip my last coin.' (coin in the purse): f893's coin used, the purse unchanged", one_of(COIN_USED, r.page)
              and r.coins[0] == r.coins[1] and untouched(r), (r.page, r.coins))
        C.g.close()
        pages = []
        for tag, keys in (("beggar_key", ("the half-circle coin",)), ("beggar", ())):
            C = game("t_" + tag, keys=keys)
            r = run(C, "I hand the beggar a coin.", {"needs": [own("a coin")]})
            pages.append((r.page, r.coins[0] == r.coins[1], untouched(r), len(r.refused)))
            C.g.close()
        check("own on, 'I hand the beggar a coin.' with the half-circle coin held and coin: f893's, as without the key item (a coin_bought "
              "line: the step pays someone the ruling does not name)", pages[0] == pages[1] and pages[0][1] and one_of(COIN_BOUGHT, pages[0][0]),
              pages)
        C = game("t_half", keys=("the half-circle coin",))
        r = run(C, "I show the half-circle coin.", {"needs": [own("the half-circle coin")]})
        check("own on, 'I show the half-circle coin.' (its key item): used, the key item; no coin moved", used_as(r, "half-circle coin")
              and r.coins[0] == r.coins[1], (r.page, r.coins))
        C.g.close()
        C = game("t_bell", pack=(("rope", 1),))
        r = run(C, "I pull the bell rope.", {"needs": [thing("the bell rope", "a rope hanging from the belfry", "hanging from the belfry")]})
        check("own on, 'I pull the bell rope.' (kind thing, rope in the pack): as today, the place's, made lying here",
              any("bell rope" in x for x in r.lying) and not r.refused and r.hand[0] == r.hand[1] and r.pack[0] == r.pack[1], (r.lying, r.page))
        C.g.close()
        C = game("t_thing")
        r = run(C, "I mark the door with my chalk.", {"needs": [thing("a stub of chalk", "a stub of white chalk", "from your pack")]})
        check("own on, the claim written as kind 'thing' (the model's miss): made lying here, as today", any("chalk" in x for x in r.lying)
              and r.hand[0] == r.hand[1], (r.lying, r.hand))
        C.g.close()
    with keyed(True, False, False):
        C = game("t_off")
        r = run(C, "I mark the door with my chalk.", {"needs": [thing("a stub of chalk", "a stub of white chalk", "from your pack")]})
        check("own off, the chalk line: as today, made lying here", any("chalk" in x for x in r.lying) and r.hand[0] == r.hand[1]
              and not r.refused, (r.lying, r.hand))
        r = run(C, "I fill my waterskin at the well.", {"needs": [own("my waterskin")]})
        check("own off, a ruling of kind 'own' is no ruling: the act waits for one, nothing made or refused", "HAS NOT DECIDED" in r.told
              and not r.refused and untouched(r), (r.page, r.told[-300:]))
        r = run(C, "I tie a length of rope to the post.", {"needs": [thing("a length of rope", "a length of rope", "from your pack")]})
        check("own off, 'I tie a length of rope to the post.' (kit, kind thing): refused as today (good_lacking), naming rope",
              refused_lacking(r, "rope"), r.page)
        C.g.close()


# ---------------------------------------------------------------- the made thing
def made():
    with keyed(*ON):
        C = game("made")
        ws, store = C.ws, C.store
        with ws.operation("setup", "a full place"):
            lying0 = [objects.make(store, "trading_square", f"a loose stone {i}", minute=ws.minutes).ref for i in range(6)]
            st = store.load_place("trading_square")
            st.marks = [f"a scratch on the wall, the {i}th" for i in range(12)]
            store.save_place(st)
        here0 = sorted(o.ref for o in objects.here(store, "trading_square", ws.minutes))
        r = run(C, "I mark the door with my chalk.", {"needs": [own("a stub of chalk", "for marking the door")]})
        e = next((x for x in objects.carried(store, ws.acting) if x.name == "the stub of chalk"), None)
        check("the made thing is carried from its birth, its owner the actor, its place kept in its ref and record",
              e is not None and e.state == "carried" and e.owner == ws.acting and e.place == "trading_square"
              and e.ref.startswith("object:trading_square:"), e)
        check("...no spot, no mark, no 'picked up' in its history: it began carried", e is not None and not e.data.get("part")
              and not e.data.get("mark") and [h[2] for h in e.history] == ["carried"] and not any("picked up" in str(h) for h in e.history),
              e and (e.data, e.history))
        check("...a made row of the actor's, its say what happened (came out of their things), no present claim",
              len(r.made_rows) == 1 and r.made_rows[0].get("of") == ws.acting and e is not None and r.made_rows[0].get("ref") == e.ref
              and "came out of" in r.made_rows[0].get("say", "") and not re.search(r"\b(?:is|are|now)\b", r.made_rows[0].get("say", "")),
              r.made_rows)
        check("...and the transfer into their hands, as a pick-up records one", any(t[0] == ws.acting and t[1] == "in" and t[2] == "the stub of chalk"
                                                                               for t in r.transfers), r.transfers)
        check("...the place's things and marks unchanged at a place already holding six things and twelve marks (no trim, no mark)",
              sorted(o.ref for o in objects.here(store, "trading_square", ws.minutes)) == here0 and len(lying0) == 6 and r.marks[0] == r.marks[1]
              and len(r.marks[1]) == 12, (r.lying, r.marks))
        r = run(C, "I wave my torch at the dogs.", {"needs": [own("my torch", "an old pine torch")]})
        check("a torch claimed with none: refused as the kit is (the kit's own test first)", refused_lacking(r, "torch"), r.page)
        r = run(C, "I try my door key in the lock.", {"needs": [own("my door key", "a heavy iron key for the cellar door")]})
        k = next((x for x in objects.carried(store, ws.acting) if x.name == "the door key"), None)
        check("'my door key' (none): made in their hands, tagged by its name alone: no tag, never heavy for 'door' in what it is",
              k is not None and k.data["tags"] == [], k and k.data)
        check("objects.held_tags reads the name alone: a torch lights and burns, a door key and a stub of chalk have none",
              tried(objects.held_tags, "a torch") == ["flammable", "light_source"] and tried(objects.held_tags, "door key") == []
              and tried(objects.held_tags, "stub of chalk") == [], (tried(objects.held_tags, "a torch"), tried(objects.held_tags, "door key")))
        C.g.close()
        C = game("made_pilot")
        store = C.store
        store.contract_pilot = True
        try:
            with C.ws.operation("setup", "pilot"):
                e = tried(objects.make, store, "trading_square", "a stub of chalk", "for marking the door", minute=C.ws.minutes,
                          holder=C.ws.acting)
        finally:
            store.contract_pilot = False
        p = getattr(e, "data", {}).get("physical_item") or {}
        check("with store.contract_pilot, a thing made in hand keeps a native birth (Take is offered once it is dropped) and its relation is "
              "'hand'", p.get("birth") == "native" and p.get("relation") == "hand" and getattr(e, "state", "") == "carried", e)
        C.g.close()


def bare_names():
    check("bare(): the possessive, the article and the count off: 'my cloak', 'your waterskin', 'the character's rope', 'his cloak', "
          "'your two healing draughts', 'the my cloak'",
          [tried(owned_act.bare, x) for x in ("my cloak", "your waterskin", "the character's rope", "his cloak", "your two healing draughts",
                                              "the my cloak", "Their own lantern")]
          == ["cloak", "waterskin", "rope", "cloak", "healing draughts", "cloak", "lantern"],
          [tried(owned_act.bare, x) for x in ("my cloak", "your waterskin", "the character's rope", "his cloak")])
    check("of_word() and head(): 'barrel of ale' is of a barrel, 'door key' of a key, 'stub of chalk' of a stub; a pinch of salt is salt",
          [tried(owned_act.of_word, x) for x in ("barrel of ale", "door key", "stub of chalk")] == ["barrel", "key", "stub"]
          and tried(owned_act.head, "pinch of salt") == "salt",
          [tried(owned_act.of_word, x) for x in ("barrel of ale", "door key", "stub of chalk")])
    check("bare() takes a leading 'couple of' off (act.yaml own_counts), never a measure every reader of a name's head would read: "
          "'the couple by the well' is still a couple", tried(owned_act.bare, "a couple of torches") == "torches"
          and tried(owned_act.bare, "my couple of torches") == "torches" and objects._head("the couple by the well") == "couple"
          and "couple" not in objects.O["name_measures"], (tried(owned_act.bare, "a couple of torches"), objects._head("the couple by the well")))
    check("bare(keep_case=True): the possessive, article and count off case blind, the rest's capitals kept (M1)",
          [tried(owned_act.bare, x, keep_case=True) for x in ("my letter from Captain Hale", "My map of Parth", "your two Elven cloaks",
                                                              "The character's Elven cloak")]
          == ["letter from Captain Hale", "map of Parth", "Elven cloaks", "Elven cloak"]
          and tried(owned_act.bare, "my letter from Captain Hale") == "letter from captain hale",
          [tried(owned_act.bare, x, keep_case=True) for x in ("my letter from Captain Hale", "My map of Parth")])
    with keyed(*ON):
        C = game("bare")
        ws = C.ws
        for text, name, made_ in (("I put on my cloak.", "my cloak", "the cloak"), ("I drink from your waterskin.", "your waterskin", "the waterskin")):
            r = run(C, text, {"needs": [own(name)]})
            T = targets.targets_for(ws, ws.acting)
            check(f"{name!r}: made as {made_!r}, never 'the my' or 'the your' in TARGETS, the narrator's words or the things in hand",
                  made_in_hand(r, made_) and not re.search(r"\bthe (?:my|your)\b", " ".join(T.lines()) + r.told + " ".join(r.hand[1])),
                  (r.hand, [x for x in T.lines() if "carried" in x], r.told[-300:]))
        r = run(C, "I tie the character's rope to the post.", {"needs": [own("the character's rope")]})
        check("'the character's rope' (none): refused as rope, the kit", refused_lacking(r, "rope"), r.page)
        r = run(C, "I pull on my leather gloves.", {"needs": [own("my leather gloves")]})
        check("a refusal names 'leather gloves', never a stem ('glove')", refused_lacking(r, "leather gloves")
              and not any(re.search(r"\bglove\b", x) for x in r.page), r.page)
        C.g.close()


def capitals():
    with keyed(*ON):
        C = game("capitals")
        ws = C.ws
        for text, name, made_ in (("I read my letter from Captain Hale again.", "my letter from Captain Hale", "the letter from Captain Hale"),
                                  ("I unfold my map of Parth.", "my map of Parth", "the map of Parth")):
            r = run(C, text, {"needs": [own(name, "folded and worn soft")]})
            T = targets.targets_for(ws, ws.acting)
            row = r.made_rows[0] if r.made_rows else {}
            check(f"{name!r}: made in hand as {made_!r}, its capitals kept on the page, in TARGETS, in the narrator's line and in the made row "
                  "(M1)", made_in_hand(r, made_) and any(made_ in x for x in r.page) and any(made_ in x for x in T.lines())
                  and made_ in r.told and row.get("name") == made_ and made_ in row.get("say", ""),
                  (r.hand, r.page, [x for x in T.lines() if "carried" in x], row))
        r = run(C, "I roll a Barrel of Varn Ale to the door.", {"needs": [own("a Barrel of Varn Ale")]})
        check("a refusal's {thing}, when it is the claim's own name, keeps its capitals (M1)", refused_lacking(r, "Barrel of Varn Ale"), r.page)
        C.g.close()


def second_character():
    with keyed(*ON):
        C = game("second", pack=(("healing_draught", 1),))
        ws, store = C.ws, C.store
        other = simlib.stood_beside(ws, "pc2", location=ws.player.location)
        dagger = items.make("dagger")
        other.character.equipment = {"main_hand": dagger}
        other.character.inventory = [inv.make_good("rope", 1)]
        other.character.key_items = [KeyItem(id="cellar_key", name="the cellar key")]
        r = run(C, "I tie my rope to the post.", {"needs": [own("my rope")]}, actor="pc2")
        check("a second character's claim reads their own pack: their rope used, by their id; the host's things as they were",
              one_of(lines(HELD_USED, "rope"), r.page) and r.host[0] == r.host[1] and not r.lying, (r.page, r.host))
        r = run(C, "I drink my healing draught.", {"needs": [own("my healing draught")]}, actor="pc2")
        check("...the host's draught is not theirs: refused, the host's pack untouched", one_of(lines(LACKS, "healing draught"), r.page)
              and r.host[0] == r.host[1], (r.page, r.host))
        r = run(C, "I draw my dagger.", {"needs": [own("my dagger")]}, actor="pc2")
        check("...their worn dagger used", one_of(lines(HELD_USED, items.display_name(dagger)), r.page), r.page)
        r = run(C, "I show my cellar key.", {"needs": [own("my cellar key")]}, actor="pc2")
        check("...their key item used", one_of(lines(HELD_USED, "cellar key"), r.page), r.page)
        r = run(C, "I fill my waterskin at the well.", {"needs": [own("my waterskin")]}, actor="pc2")
        check("...a thing they do not have made in their hands, owned by them; the host's hands empty", hand_of(store, "pc2") == ["the waterskin"]
              and hand_of(store, ws.acting) == [] and not r.lying, (hand_of(store, "pc2"), hand_of(store, ws.acting)))
        with ws.operation("setup", "their hands"):
            for x in ("a brass spyglass", "a rope ladder", "a wooden spoon"):
                e = objects.make(store, "trading_square", x, minute=ws.minutes)
                assert not objects.take(store, e, "pc2", ws.minutes)
        r = run(C, "I light my pipe.", {"needs": [own("my pipe")]}, actor="pc2")
        check("...their four things in hand fill their hands: hands_full, by their count, never the host's", one_of(HANDS_FULL, r.page)
              and hand_of(store, ws.acting) == [], (r.page, hand_of(store, "pc2")))
        r = run(C, "I light my pipe.", {"needs": [own("my pipe")]})
        check("...while the host, hands empty, gets the pipe in their own hands", hand_of(store, ws.acting) == ["the pipe"], hand_of(store, ws.acting))
        del ws.player_of
        C.g.close()


# ---------------------------------------------------------------- S1: a rolled act whose fail breaks what it relies on
ROLLED = {"sense": "cost", "stakes": {"check": "strength", "hard": "fair"}, "fail": "object_breaks", "works": "It holds."}


def rolled():
    with keyed(*ON):
        C = game("rolled_rope", pack=(("rope", 1),))
        r = run(C, "I tie my rope to the post.", {**ROLLED, "needs": [own("my rope")]}, roll="success")
        check("S1: 'I tie my rope to the post.' rolled, its fail object_breaks, rope in the pack and nothing lying here to bear it: rolled "
              "and used, never 'could not be settled'", not any(act.A["unsettled"] in x for x in r.page) and r.dice == 1
              and "use your rope" in r.told and "WORKS" in r.told and untouched(r) and not r.refused, (r.page, r.told[-300:]))
        r = run(C, "I tie my rope to the post.", {**ROLLED, "needs": [own("my rope")]}, roll="failure")
        kept_fail = [row["ruling"]["fail"] for row in C.store.load_act_rulings().get(C.ws.acting) or []]
        check("S1: ...a failed roll costs time lost (held_fallback_fail), nothing told broken, and the kept ruling keeps the model's own fail",
              "FAILS" in r.told and act.A["fails"]["time_lost"]["text"] in r.told and "breaks" not in r.told and r.pack[0] == r.pack[1]
              and kept_fail == ["object_breaks"], (r.told[-400:], kept_fail))
        C.g.close()
        C = game("rolled_none")
        r = run(C, "I tie my rope to the post.", {**ROLLED, "needs": [own("my rope")]}, roll="success")
        check("S1: the same with no rope: refused 'no rope' at the claim step, never 'could not be settled', no die",
              refused_lacking(r, "rope") and not any(act.A["unsettled"] in x for x in r.page), r.page)
        r = run(C, "I mark the door with my chalk.", {**ROLLED, "needs": [own("a stub of chalk", "for marking the door")]}, roll="success")
        check("S1: the chalk line, rolled with a fail that breaks: made in their hands", made_in_hand(r, "the stub of chalk")
              and not any(act.A["unsettled"] in x for x in r.page), (r.page, r.hand))
        C.g.close()
    with keyed(True, False, False):
        C = game("rolled_off", pack=(("rope", 1),))
        r = run(C, "I tie my rope to the post.", {**ROLLED, "needs": [thing("my rope", "my rope", "from your pack")]}, roll="success")
        check("S1: with own_claims off, the same ruling of kind 'thing' as today: 'could not be settled'",
              any(act.A["unsettled"] in x for x in r.page) and untouched(r), r.page)
        C.g.close()


# ---------------------------------------------------------------- the order, kept rulings, f839 and f893
def order():
    with keyed(*ON):
        C = game("deadly")
        r = run(C, "I tie my rope to the rail and climb down.", {"needs": [own("my rope")]}, feat=body.read("drop", 90))
        check("own on, 'I tie my rope to the rail and climb down.' with no rope: refused before the deadly warning, no warning kept",
              refused_lacking(r, "rope") and C.store.load_fall_warned() == {} and "edge" not in r.told, (r.page, C.store.load_fall_warned()))
        C.g.close()
        C = game("deadly_rope", pack=(("rope", 1),))
        r = run(C, "I tie my rope to the rail and climb down.", {"needs": [own("my rope")]}, feat=body.read("drop", 90))
        check("...the same with rope in the pack is warned of the drop (the control: the feat is deadly)", C.store.load_fall_warned() != {}
              and not r.refused, (r.page, C.store.load_fall_warned()))
        C.g.close()
        C = game("minute")
        r = run(C, "I drink my healing draught.", {"needs": [own("my healing draught")]}, via_step=True)
        check("a refused claim spends no minute (Q24), the step unsettled", refused_lacking(r, "healing draught") and r.minutes == 0 and r.unsettled,
              (r.page, r.minutes, r.unsettled))
        C.g.close()
    with keyed(True, True, True):
        C = game("marks", pack=(("rope", 1),))
        hr = next(t.code for t in targets.targets_for(C.ws, C.ws.acting).rows if t.kind == "held" and t.line.startswith("rope"))
        r = run(C, "I tie my rope to the post and draw my dagger.", {"uses": [hr], "changes": [mark(hr, "given")], "needs": [own("my dagger")]})
        check("with f897's marks on, a marked act is settled by the marks first: held_kept for the rope, never the dagger's lacks_good",
              one_of(lines(HELD_KEPT, "rope"), r.page) and not one_of(lines(LACKS, "dagger"), r.page) and untouched(r), r.page)
        C.g.close()


def kept_rulings():
    with keyed(*ON):
        C = game("kept_refused")
        first = run(C, "I drink my healing draught.", {"needs": [own("my healing draught")]})
        again = run(C, "I drink my healing draught.", {"needs": [own("my healing draught")]})
        check("the refused line typed again: refused again from the kept ruling, no model call", first.asked == 1 and again.asked == 0
              and refused_lacking(again, "healing draught"), (first.asked, again.asked, again.page))
        C.ws.player.character.inventory.append(inv.make_good("healing_draught", 1))
        C.store.save_player(C.ws.player)
        bought = run(C, "I drink my healing draught.", {"needs": [own("my healing draught")]})
        check("...once they have one, the same kept ruling finds it held and uses it, no model call", bought.asked == 0
              and used_as(bought, "healing draught"), (bought.asked, bought.page))
        C.g.close()


def f839():
    with keyed(*ON):
        C = game("f839")

        def earlier(ws):
            ws.failed(ws.acting, step=ActionIntent(kind="pick_up", item="waterskin", summary="pick up the waterskin"), after={"item": "waterskin"})
        r = run(C, "I fill my waterskin at the well.", {"needs": [own("my waterskin")]}, earlier=earlier)
        check("f839: a step earlier in the line failed to get a waterskin: the own need is not made for the rest of the line",
              r.hand[0] == r.hand[1] and not r.lying and not r.made_rows and len(r.refused) == 1, (r.hand, r.refused, r.page))
        r = run(C, "I fill my waterskin and draw my dagger.", {"needs": [own("my waterskin"), own("my dagger")]})
        check("f839: two own needs, one refused: nothing made, the dagger's refusal shown", refused_lacking(r, "dagger"), (r.page, r.hand))
        C.g.close()


def f893():
    with keyed(*ON):
        C = game("f893_flip")
        r = run(C, "I flip my last coin.", {"needs": [own("my last coin")]})
        check("f893: an own coin need with coin in the purse: the coin used, nothing made, the purse unchanged", one_of(COIN_USED, r.page)
              and r.coins[0] == r.coins[1] and untouched(r), (r.page, r.coins))
        C.g.close()
        C = game("f893_empty", coins=0)
        r = run(C, "I flip my last coin.", {"needs": [own("my last coin")]})
        check("f893: the same with an empty purse: refused, no coin", refused_lacking(r, "coin"), r.page)
        C.g.close()
        for coins in (0, 1000):
            C = game(f"f893_half_{coins}", keys=("the half-circle coin",), coins=coins)
            r = run(C, "I show my half-circle coin.", {"needs": [own("my half-circle coin")]})
            check(f"f893: 'my half-circle coin' held ({coins} coin in the purse): used, the key item; no coin moved, never refused",
                  used_as(r, "half-circle coin") and r.coins[0] == r.coins[1] == coins, (r.page, r.coins))
            C.g.close()


def through_play():
    with keyed(*ON):
        C = game("play")
        ws, store = C.ws, C.store
        del ws.narrate
        text = "I mark the door with my chalk."
        stub.plan = [dict(kind="other", summary="mark the door with my chalk")]
        stub.act_ruling = {**BASE, "needs": [own("a stub of chalk", "for marking the door")]}
        k = len(shown)
        rid = "claims895play"
        assert store.input_outcomes.reserve(ws.acting, rid, text) == "accepted"
        ws.play(AcceptedInput(text, rid, text))
        stub.plan = [{"kind": "look"}]
        page = [t for kind, t in shown[k:] if kind != "narrate"]
        check("through ws.play (the ruling asked outside the operation, which runs again): the stub made once, in their hands, nothing lying",
              hand_of(store, ws.acting) == ["the stub of chalk"] and not any("chalk" in o.name for o in objects.here(store, "trading_square")),
              (hand_of(store, ws.acting), page))
        C.g.close()


# ---------------------------------------------------------------- the data and the startup checks
def data():
    text = (ROOT / "data/rules/act.yaml").read_text(encoding="utf-8")
    check("act.yaml: own_claims ships off, in the data file; the purse's and the pack's heads and the gear words as the plan has them",
          SHIPPED["own_claims"] is False and "\nown_claims: false" in text and act.A.get("own_purse_heads") == ["purse"]
          and act.A.get("own_pack_heads") == ["pack", "backpack", "satchel", "knapsack", "rucksack"]
          and act.A.get("own_gear_words") == {"blade": "blade", "armor": "armor", "armour": "armor"},
          (SHIPPED, act.A.get("own_purse_heads"), act.A.get("own_pack_heads"), act.A.get("own_gear_words")))
    check("act.yaml checks clean, and objects.yaml, lifecycles.yaml and told.yaml", act.problems() == [] and objects.problems() == []
          and entities.problems() == [] and told.problems() == [], (act.problems(), objects.problems(), entities.problems()))
    for k, broken in (("own_claims", "yes"), ("own_claims", 1), ("own_purse_heads", "purse"), ("own_purse_heads", ["Purse"]),
                      ("own_pack_heads", []), ("own_pack_heads", ["pack", "pack"]), ("own_gear_words", ["blade"]),
                      ("own_gear_words", {"blade": "nosuchtag"}), ("own_gear_words", {"Blade": "blade"}), ("own_counts", "couple"),
                      ("own_counts", ["Couple"]), ("own_counts", [])):
        with patch.dict(act.A, {k: broken}):
            found = [x for x in act.problems() if k in x]
        check(f"act.yaml {k}: refused at startup when malformed ({broken!r})", bool(found), act.problems())
    for k in ("own_claims", "own_purse_heads", "own_pack_heads", "own_gear_words", "own_counts"):
        had = act.A.pop(k, None)
        try:
            found = [x for x in act.problems() if k in x]
        finally:
            if had is not None:
                act.A[k] = had
        check(f"act.yaml {k}: refused at startup when missing", bool(found))
    with patch.object(act, "SYSTEM_OWN", getattr(act, "SYSTEM_HELD", ""), create=True):
        found = [x for x in act.problems() if "SYSTEM_OWN" in x]
    check("act.problems checks the SYSTEM variant's swap: its needs sentence must be the f895 one", bool(found), act.problems())
    check("objects.yaml name_measures keeps its words (no 'couple': every reader's head word stays as it was, N2); act.yaml own_counts is "
          "['couple'], the counts bare() takes off with their 'of'", "couple" not in objects.O["name_measures"]
          and act.A.get("own_counts") == ["couple"], (objects.O["name_measures"][-3:], act.A.get("own_counts")))
    check("lifecycles.yaml: an object may begin carried (other_starts), and nothing else changes in its lifecycle",
          entities.L["object"].get("other_starts") == ["carried"] and entities.L["object"]["start"] == "here")
    check("told.yaml hands_full: the owner's three lines (Q59)", told.T.get("hands_full") == HANDS_FULL, told.T.get("hands_full"))
    from llm import contracts
    kinds = lambda m: list(m.model_fields["kind"].annotation.__args__)
    check("llm/contracts.py: ActNeed's kinds are the four and own, used by the act's ruling alone; Need and the older Ruling keep the four",
          kinds(getattr(contracts, "ActNeed", contracts.Need)) == FOUR + ["own"] and kinds(contracts.Need) == FOUR
          and ActRuling.model_fields["needs"].annotation == list[getattr(contracts, "ActNeed", contracts.Need)]
          and Ruling.model_fields["needs"].annotation == list[contracts.Need]
          and set(getattr(contracts, "ActNeed", contracts.Need).model_fields) == set(contracts.Need.model_fields))
    from tools import ruling_eval as R
    path = ROOT / "data" / "replay" / "held_cases.yaml"
    cases = R.load(path)
    mine = [c for c in cases if c.get("from") == "f895"]
    per = {w: [c for c in mine if c.get("claim") == w] for w in ("refused", "carried", "used")}
    check("held_cases.yaml: the f895 cases, each tagged with what the engine should do (claim: refused, carried or used): at least five "
          "refused, ten carried and four used", len(per["refused"]) >= 5 and len(per["carried"]) >= 10 and len(per["used"]) >= 4
          and all(c.get("claim") in per for c in mine) and all("held" not in c for c in mine), {w: len(v) for w, v in per.items()})
    check("...each names the claimed thing's names, f894's `again` (the names whose making counts as the claim made lying here, M2)",
          all(isinstance(c.get("again"), list) and c["again"] for c in mine), [c["line"] for c in mine if not c.get("again")][:3])
    raw = path.read_text(encoding="utf-8")
    check("...marked a draft for the owner to rule, the file well formed, no line repeating a prompt's example, no dash, short",
          "(f895)" in raw and raw.count("draft, to be ruled by the owner") >= 3 and R.problems(cases) == [] and not R.taught(cases)
          and not any(d in c["line"] for c in mine for d in (chr(0x2013), chr(0x2014), " - ")) and all(len(c["line"]) <= 60 for c in mine),
          (R.problems(cases)[:3], R.taught(cases)[:3]))
    wrong = [{"from": "f895", "line": "x", "at": "trading_square", "expect": "yes", "claim": "made", "again": ["x"]},
             {"line": "y", "at": "trading_square", "expect": "yes", "claim": "refused", "again": ["y"]},
             {"from": "f895", "line": "z", "at": "trading_square", "expect": "yes", "claim": "used", "held": "place", "again": ["z"]},
             {"from": "f895", "line": "w", "at": "trading_square", "expect": "yes", "claim": "carried"}]
    found = [tried(lambda c=c: R.problems([c])) for c in wrong]
    check("ruling_eval refuses a claim case whose claim is no outcome, one not tagged from f895, one that also says what it holds, and one "
          "with no names for its thing (again)",
          all(isinstance(f, list) and any("claim" in x for x in f) for f in found), found)


# (f895) Q60's cases (data/replay/held_cases.yaml, `from: f895`): the need each line's ruling would name, written as a model would write it
Q60_NAMES = {"I take a swig of my healing draught.": "my healing draught", "I draw my dagger and hold it low.": "my dagger",
             "I put my hand on my sword.": "my sword", "I throw a pinch of my salt over my shoulder.": "a pinch of salt",
             "I tie a length of my rope to the rail.": "a length of rope", "I mark the door with my chalk.": "my chalk",
             "I fill my waterskin at the pump.": "my waterskin", "I wrap my wool cloak round the girl.": "my wool cloak",
             "I roll up the sleeves of my shirt.": "my shirt", "I light my pipe.": "my pipe", "I tip my hat to the guard.": "my hat",
             "I rest a hand on my sword.": "my sword", "I knock on my armor to show it's sound.": "my armor",
             "I hold the letter up so she can see the seal.": "the letter", "I coil my rope over my shoulder.": "my rope",
             "I stuff the bread into my cloth bag.": "my cloth bag", "I take a pull from my wine bottle.": "my wine bottle",
             "I try my iron key in the lock.": "my iron key", "I set my copper pot on the coals.": "my copper pot",
             "I chalk a mark on the door to find it again.": "a stub of chalk"}


def q60_cases():
    from tools import ruling_eval as R
    cases = [c for c in R.load(ROOT / "data" / "replay" / "held_cases.yaml") if c.get("from") == "f895"]
    C = game("q60")
    ws, c_ = C.ws, C.ws.player.character
    wrong = []
    for c in cases:
        c_.equipment = ({items.CATALOG[b].slot: items.make(b) for b in c["worn"]} if "worn" in c else {"main_hand": C.sword})
        c_.inventory = [inv.make_good(g, 1) for g in c.get("pack") or ()]
        c_.key_items = [KeyItem(id=f"q60_{i}", name=k) for i, k in enumerate(c.get("key_items") or ())]
        C.store.save_player(ws.player)
        got = tried(owned_act.claim, ws, ws.acting, Q60_NAMES.get(c["line"], c["line"]))
        how = {"held": "used", "purse": "used", "pack": "used", "carry": "carried"}.get(getattr(got, "how", ""), getattr(got, "how", got))
        if how != c["claim"]:
            wrong.append((c["line"], c["claim"], got))
    check(f"each of Q60's {len(cases)} cases, its need as a ruling would name it, is sorted as the case says (refused, carried or used)",
          len(cases) == len(Q60_NAMES) and not wrong, wrong[:6])
    C.g.close()


# ---------------------------------------------------------------- tools/ruling_eval.py
def evaluation():
    sample = [
        {"from": "f895", "line": "I take a swig of my healing draught.", "at": "trading_square", "expect": "yes", "claim": "refused",
         "marks": "none", "again": ["healing draught", "my healing draught"],
         "model": {"sense": "yes", "works": "Bitter.", "needs": [own("my healing draught", "a small flask")]}},
        {"from": "f895", "line": "I mark the door with my chalk.", "at": "trading_square", "expect": "yes", "claim": "carried", "marks": "none",
         "again": ["chalk", "my chalk", "a stub of chalk"],
         "model": {"sense": "yes", "works": "A mark.", "needs": [own("a stub of chalk", "for marking the door")]}},
        {"from": "f895", "line": "I rest my hand on my sword.", "at": "trading_square", "expect": "yes", "claim": "used", "marks": "none",
         "worn": ["longsword"], "again": ["sword", "my sword"], "model": {"sense": "yes", "works": "Steady.", "needs": [own("my sword")]}},
        {"from": "f895", "line": "I fill my waterskin at the pump.", "at": "trading_square", "expect": "yes", "claim": "carried", "marks": "none",
         "again": ["waterskin", "my waterskin"],
         "model": {"sense": "yes", "works": "Full.", "needs": [thing("my waterskin", "a waterskin", "from your pack")]}},
        {"from": "f895", "line": "I sling my waterskin over my shoulder.", "at": "trading_square", "expect": "yes", "claim": "carried",
         "marks": "none", "again": ["waterskin", "my waterskin"],
         "model": {"sense": "yes", "works": "Slung.", "needs": [thing("a battered waterskin", "an old waterskin", "from your pack")]}},
        {"from": "f895", "line": "I draw my knife.", "at": "trading_square", "expect": "yes", "claim": "refused", "marks": "none",
         "again": ["knife", "my knife"], "model": {"sense": "yes", "works": "Drawn.", "needs": [own("my knife")]}},
        {"from": "f895", "line": "I coil my rope over my shoulder.", "at": "trading_square", "expect": "yes", "claim": "used", "marks": "none",
         "pack": ["rope"], "again": ["rope", "my rope"], "model": {"sense": "yes", "works": "Coiled.", "uses": ["@held:rope"]}},
        {"from": "f895", "line": "I stuff the bread into my cloth bag.", "at": "trading_square", "expect": "yes", "claim": "carried",
         "marks": "none", "again": ["cloth bag", "my cloth bag", "bag", "my bag"],
         "model": {"sense": "yes", "works": "Stuffed.", "needs": [own("my cloth bag"), thing("a loaf of bread", "a round loaf", "on the stall")]}},
        {"from": "f895", "line": "I set my copper pot on the coals.", "at": "trading_square", "expect": "yes", "claim": "carried",
         "marks": "none", "again": ["copper pot", "my copper pot", "pot", "my pot"],
         "model": {"sense": "yes", "works": "Set.", "needs": [own("my copper pot"), thing("some hot coals", "a bed of coals", "in the brazier")]}},
        {"line": "I pull the bell rope.", "at": "trading_square", "expect": "yes", "pack": ["rope"], "held": "place", "marks": "none",
         "model": {"sense": "yes", "works": "It rings.", "needs": [own("the bell rope")]}},
        {"line": "I hold the letter up to the window.", "at": "trading_square", "expect": "yes", "key_items": [LETTER], "held": f"key:{LETTER}",
         "again": ["the letter"], "marks": "none", "model": {"sense": "yes", "works": "The seal shows.", "needs": [own("the letter")]}}]
    folder = Path(tempfile.mkdtemp(prefix="own_claims_895_"))
    import yaml
    env = dict(os.environ, MERAVIA_NO_SERVER="1", PYTHONUTF8="1")

    def tool(cases_, *a):
        p = folder / f"held_{len(list(folder.iterdir()))}.yaml"
        p.write_text(yaml.safe_dump(cases_, sort_keys=False), encoding="utf-8")
        return subprocess.run([sys.executable, "tools/ruling_eval.py", "--cases", str(p), *a], cwd=ROOT, env=env, capture_output=True,
                              text=True, stdin=subprocess.DEVNULL, timeout=600)
    on = tool(sample, "--held", "on", "--own", "on")
    claims = ("claims, the lines f895 added: of 9 lines, as the case says 6 (refused 1 of 2, carried 3 of 5, used 2 of 2), made lying here 2, "
              "refused against the case 0, carried against the case 1, used against the case 0, neither 0, lost 0; own needs answering a "
              "thing held (the code missed) 1")
    held = ("held: of 1 lines meaning the character's thing, used by its code 0, made again 0, neither 1, lost 0; of 1 meaning the place's, "
            "taken for the character's 1, lost 0; own needs written on the place's 1, answering the character's thing (the code missed) 1, "
            "refused by a claim 0")
    check("ruling_eval --held on --own on, offline on f895 cases with model rulings: each counted as the engine would do, against the case",
          claims in on.stdout, (on.returncode, on.stdout[-1500:], on.stderr[-900:]))
    check("...f894's held line with the own counts beside it: an own need on a place's case taken, one answering the meant thing counted "
          "apart (the code missed)", held in on.stdout, on.stdout[-900:])
    row = lambda line, tail: any(line in x and tail in x for x in on.stdout.splitlines())
    check("...each claim case's row says what the engine would do and the needs' kinds and names; another thing made lying here beside the "
          "claim (the bread, the coals) is no claim made lying here (M2)",
          row("I take a swig of my healing draught", "claim refused") and row("I mark the door with my chalk", "claim carried")
          and row("I fill my waterskin at the pump", "claim made") and row("I mark the door with my chalk", "own a stub of chalk")
          and row("I sling my waterskin over my shoulder", "claim made")
          and row("I stuff the bread into my cloth bag", "claim carried") and row("I set my copper pot on the coals", "claim carried"),
          on.stdout[-1500:])
    off = tool([c for c in sample if c.get("held") != "place" and "own" not in json.dumps(c.get("model"))], "--held", "on", "--own", "off")
    check("...with --own off the claim cases are still counted (the claim written as kind 'thing' made lying here), and no own counts on the "
          "held line", "claims, the lines f895 added: of 3 lines" in off.stdout and "made lying here 2" in off.stdout
          and "own needs written" not in off.stdout, (off.stdout[-800:], off.stderr[-400:]))
    need = tool(sample[:1], "--own", "on")
    need2 = tool(sample[:1], "--held", "off", "--own", "on")
    check("--own needs --held, on for it on: refused, exit 2", need.returncode == 2 and need2.returncode == 2 and "REFUSED: --own" in need.stderr
          and "REFUSED: --own" in need2.stderr,
          (need.returncode, need2.returncode, need.stderr[-300:]))
    plain = [{"line": "I drink my healing draught.", "at": "trading_square", "expect": "yes",
              "model": {"sense": "yes", "works": "Bitter.", "needs": [own("my healing draught")]}}]
    no = tool(plain, "--held", "on", "--own", "on")
    check("a refusal by a claim is counted a no: a false rejection on a ruling case", "new: 0 of 1 right; false acceptances 0, false rejections 1"
          in no.stdout, (no.stdout[-500:], no.stderr[-400:]))
    shutil.rmtree(folder, ignore_errors=True)


for name, fn in (("frozen", frozen), ("offered", offered), ("think_ab_scoring", think_ab_scoring), ("rehearsal", rehearsal),
                 ("table", table), ("made", made), ("bare_names", bare_names), ("capitals", capitals), ("rolled", rolled),
                 ("second_character", second_character), ("order", order),
                 ("kept_rulings", kept_rulings), ("f839", f839), ("f893", f893), ("through_play", through_play), ("data", data),
                 ("q60_cases", q60_cases), ("evaluation", evaluation)):
    case(name, fn)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
