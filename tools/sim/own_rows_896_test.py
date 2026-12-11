"""(f896) What is the character's and here is shown by a code, and an act that uses it stands (docs/design/77 "f896 alone", third
draft, approved by the owner on 2026-12-09 with Q64 (a), Q65 (a), Q66 (a) and Q67's bar). The ruling could name none of the character's
own animals, mount or places by a code, so it named them as needs and the engine made them new: a wanderer called "the my wolf" beside
Fang, a part of the place called "the my campfire" beside the camp. Behind a key (act.yaml own_rows, shipped off) TARGETS shows, read by
the acting character's id, each animal of theirs with them, their bound summon, the mount they ride where a horse can stand (act.yaml
own_mount_places), the room they rent here, their camp standing here and their home when they are at it; no change lands on these rows;
an act carried by them alone stands, the narrator told the step's own words and that nothing lasting is different, no line of its own
on the page, the step private (c201).
Held here, each case alone in a fresh game, act.yaml's keys switched in act.A as own_claims_895 switches its keys:
- key off (absent, and false): the instructions, the message, the grammar, the validation context and the kept key of a plain and a
  scoped ask (held_codes off, on, and on with held_changes; own_claims on), the targets, and the outcome of a c1-only and an o1-only act,
  byte for byte the freezes taken on c96d949 before any f896 line, with Fang, a ridden mount, a room, a camp (and a home) in the game
- key on: each row by the acting character's id, its ref and state, after the c rows; no row for a fallen, dead or stationed-away
  animal, a broken bound summon, a mount owned and not ridden, a mount ridden in an inn or a delve, a room run out or rented elsewhere, a
  camp struck, elsewhere or in another chamber of the delve, a ruined home; a second character's own rows theirs, never the host's
- every row of the plan's table with a stubbed ruling naming the code, through ws.on_other: nothing made; own rows alone: the
  narrator's words, no page line, the step private; sit through c201's own line; the rest asks no ruling; a rolled one with a breaking
  fail fails as time lost; a hire alone, a hire beside a row, a row beside a person, a change aimed at a row and dropped: as today
- own_mount_places: every type named is made by some maker (data/world, explore.yaml, the road stop, a dungeon, a home, read from the
  makers' own constants); a mount ridden on a road stop and at a discovered ford has its row, at a dungeon's place none
- the grammar offers no change on these rows; the kept ruling's key carries "|own_rows"; the same line again, no call; the wolf fallen
  between, asked again; one line through ws.play (the ruling asked outside the operation, which runs again)
- tools/ruling_eval.py offline on f896 cases with `model` rulings and --own-rows: counted as the plan's Q67 says; ruling_cases.yaml with a
  wolf and a ridden mount in both arms; held_cases.yaml's f896 cases; the data's keys checked at startup
- the build review's fixes, each written first: the bound summon by the summon's own name (S1); no mount row at a cave or a hall of an
  open type (act.yaml own_mount_not_at, S2); a row beside a person counted apart, two cases of it (S3); a stranger made under another
  form of a case's names counted made new (S4); a change dropped on someone else beside own rows refused as today (S5)
Run: python tools/sim/own_rows_896_test.py"""
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
import types
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 3)
simlib.install(stub)
shown = simlib.quiet_console()
from core.models import Companion, KeyItem
from engine import act, checks, features, inventory as inv, ledger, objects, pulse, targets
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


KEYS = ("held_codes", "held_changes", "own_claims", "own_rows")
SHIPPED = {k: act.A.get(k, "absent") for k in KEYS}


class keyed:
    """act.yaml's own_rows (and held_codes, held_changes, own_claims) set for a block (None: taken out), and put back as they were."""
    def __init__(self, rows, codes=False, changes=False, own=False):
        self.want = {"own_rows": rows, "held_codes": codes, "held_changes": changes, "own_claims": own}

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


def sha(x):
    return hashlib.sha256(x.encode("utf-8")).hexdigest()


BASE = {"sense": "yes", "why": "simple", "uses": [], "requires": [], "changes": [], "needs": [], "fail": "noticed", "works": "It is done."}
ROLLED = {"sense": "cost", "stakes": {"check": "strength", "hard": "fair"}, "fail": "object_breaks", "works": "It holds."}
PALFREY = {"id": "palfrey", "name": "a gentle palfrey", "speed": 0.2, "stamina": 0.25}
BRAM = {"id": "h1", "name": "Bram Voss", "role": "guard", "level": 3, "permanent": True}
UNSETTLED = act.A["unsettled"]
ACT_DONE = ["It works: {what}.", "Done, and this is what it comes to: {what}.", "It works, and this is all it comes to: {what}."]
OWN_KINDS = ("animal", "own_place")
LINES = {"plain": ("use my healing draught to clean the wound", "I use my healing draught to clean the wound."),
         "chalk": ("mark the door with my chalk", "I mark the door with my chalk.")}

# (f896) the freeze taken on 2026-12-09 from c96d949, before any f896 line was written (scratch f896/freeze896.py's hashes.json, the
# builder's own taken the same way and equal): sha256 of what act.ask sends for a fixed game with Fang, a ridden mount, a rented room
# and a standing camp at the trading square (instructions, message, the grammar of the class shape() returns, the validation context),
# the kept key and the targets, with held_codes off, on, and on with held_changes, and Ruling.model_json_schema()
FREEZE = {'Ruling_schema': 'a12097a113d2496cdef81d58b86e78345ac1665e0b8fd26a7377a58fe99d5ba2',
 'held0_changes0.targets': ['f1 the yard gate: a wooden yard gate',
                            'o1 the chipped cup',
                            'o2 the brass spyglass (carried by you)',
                            "r1 the King's Pass, to Ironvein",
                            "r2 the King's Road, to Willowmead",
                            'r3 the Old Quarry Road, to Greyhollow',
                            'r4 the Red Road, to Redstone',
                            'r5 the Salt Road, to Kelpmoor'],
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
 'held1_changes0.targets': ['f1 the yard gate: a wooden yard gate',
                            'o1 the chipped cup',
                            'o2 the brass spyglass (carried by you)',
                            'h1 copper longsword (worn: main hand)',
                            'h2 healing draught (in your pack)',
                            'h3 rope (in your pack, 2 of them)',
                            'h4 salt (in your pack)',
                            'h5 torch (in your pack)',
                            'h6 Sealed letter to Orenna (yours)',
                            'h7 an iron key (yours)',
                            "r1 the King's Pass, to Ironvein",
                            "r2 the King's Road, to Willowmead",
                            'r3 the Old Quarry Road, to Greyhollow',
                            'r4 the Red Road, to Redstone',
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
 'held1_changes1.targets': ['f1 the yard gate: a wooden yard gate',
                            'o1 the chipped cup',
                            'o2 the brass spyglass (carried by you)',
                            'h1 copper longsword (worn: main hand)',
                            'h2 healing draught (in your pack)',
                            'h3 rope (in your pack, 2 of them)',
                            'h4 salt (in your pack)',
                            'h5 torch (in your pack)',
                            'h6 Sealed letter to Orenna (yours)',
                            'h7 an iron key (yours)',
                            "r1 the King's Pass, to Ironvein",
                            "r2 the King's Road, to Willowmead",
                            'r3 the Old Quarry Road, to Greyhollow',
                            'r4 the Red Road, to Redstone',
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
 'held1_changes1.chalk_scoped.ruled_key': 'mark door with chalk|held|marks'}

# (f896) the builder's second freeze, taken the same day from c96d949 before any f896 line (scratch f896/build/freeze_extra.py): the same
# game with own_claims on (held_codes on, held_changes off and on); a game at the character's home with the same things; and the
# outcome of a c1-only and an o1-only act with the keys off, their targets as code|kind|ref|state|line
EXTRA = {'own1_held1_changes0.targets': ['f1 the yard gate: a wooden yard gate',
                                 'o1 the chipped cup',
                                 'o2 the brass spyglass (carried by you)',
                                 'h1 copper longsword (worn: main hand)',
                                 'h2 healing draught (in your pack)',
                                 'h3 rope (in your pack, 2 of them)',
                                 'h4 salt (in your pack)',
                                 'h5 torch (in your pack)',
                                 'h6 Sealed letter to Orenna (yours)',
                                 'h7 an iron key (yours)',
                                 "r1 the King's Pass, to Ironvein",
                                 "r2 the King's Road, to Willowmead",
                                 'r3 the Old Quarry Road, to Greyhollow',
                                 'r4 the Red Road, to Redstone',
                                 'r5 the Salt Road, to Kelpmoor'],
 'own1_held1_changes0.plain.system': '9b9714a53b6ff6dd48bedf147b0bb3d42c3118c78c55b361be8ae01e70038907',
 'own1_held1_changes0.plain.message': 'b09158c5867491d2b4635e60e3a0c3a0b9e051dd62678bf9af047ca8ec3d01a8',
 'own1_held1_changes0.plain.schema': 'b4e2bf32797c74f41ec66ef2202452cb66ef3e14f53de9dcdea338717f6a5f77',
 'own1_held1_changes0.plain.context': '8fa36b5fb996a8bbc69a99cb2fceb66fd5630c2b5cb1e8432184da24c7a9fe16',
 'own1_held1_changes0.plain.ruled_key': 'use healing draught clean wound|held|own',
 'own1_held1_changes0.plain_scoped.system': '9b9714a53b6ff6dd48bedf147b0bb3d42c3118c78c55b361be8ae01e70038907',
 'own1_held1_changes0.plain_scoped.message': 'ed838ff6465d62407a56858d417e3ff0f8265eb14b8c92d6ac2f0adcdff2646e',
 'own1_held1_changes0.plain_scoped.schema': 'b4e2bf32797c74f41ec66ef2202452cb66ef3e14f53de9dcdea338717f6a5f77',
 'own1_held1_changes0.plain_scoped.context': '8fa36b5fb996a8bbc69a99cb2fceb66fd5630c2b5cb1e8432184da24c7a9fe16',
 'own1_held1_changes0.plain_scoped.ruled_key': 'use healing draught clean wound|held|own',
 'own1_held1_changes0.chalk.system': '9b9714a53b6ff6dd48bedf147b0bb3d42c3118c78c55b361be8ae01e70038907',
 'own1_held1_changes0.chalk.message': 'e4f39a3d649a88e219bd705e322e9cec75a272c983bf256044ac5d022ff557c8',
 'own1_held1_changes0.chalk.schema': 'b4e2bf32797c74f41ec66ef2202452cb66ef3e14f53de9dcdea338717f6a5f77',
 'own1_held1_changes0.chalk.context': '8fa36b5fb996a8bbc69a99cb2fceb66fd5630c2b5cb1e8432184da24c7a9fe16',
 'own1_held1_changes0.chalk.ruled_key': 'mark door with chalk|held|own',
 'own1_held1_changes0.chalk_scoped.system': '9b9714a53b6ff6dd48bedf147b0bb3d42c3118c78c55b361be8ae01e70038907',
 'own1_held1_changes0.chalk_scoped.message': '7ac4e4dec60eefac86451f9bdb2238bb5ecce276ed1b51599e070952a4117de0',
 'own1_held1_changes0.chalk_scoped.schema': 'b4e2bf32797c74f41ec66ef2202452cb66ef3e14f53de9dcdea338717f6a5f77',
 'own1_held1_changes0.chalk_scoped.context': '8fa36b5fb996a8bbc69a99cb2fceb66fd5630c2b5cb1e8432184da24c7a9fe16',
 'own1_held1_changes0.chalk_scoped.ruled_key': 'mark door with chalk|held|own',
 'own1_held1_changes1.targets': ['f1 the yard gate: a wooden yard gate',
                                 'o1 the chipped cup',
                                 'o2 the brass spyglass (carried by you)',
                                 'h1 copper longsword (worn: main hand)',
                                 'h2 healing draught (in your pack)',
                                 'h3 rope (in your pack, 2 of them)',
                                 'h4 salt (in your pack)',
                                 'h5 torch (in your pack)',
                                 'h6 Sealed letter to Orenna (yours)',
                                 'h7 an iron key (yours)',
                                 "r1 the King's Pass, to Ironvein",
                                 "r2 the King's Road, to Willowmead",
                                 'r3 the Old Quarry Road, to Greyhollow',
                                 'r4 the Red Road, to Redstone',
                                 'r5 the Salt Road, to Kelpmoor'],
 'own1_held1_changes1.plain.system': '9b9714a53b6ff6dd48bedf147b0bb3d42c3118c78c55b361be8ae01e70038907',
 'own1_held1_changes1.plain.message': 'e09dc935212813572a8acd0dfe7a805ef802275f0f949a6bf597276c3546a739',
 'own1_held1_changes1.plain.schema': '4e1dcc4d8f840b212120488ea17fef5f13993300d90569c58377f48fbd35236f',
 'own1_held1_changes1.plain.context': '7dee4d04b913def10814edfea69b28421589caa6659cc74c6c49425d99e7fa35',
 'own1_held1_changes1.plain.ruled_key': 'use healing draught clean wound|held|marks|own',
 'own1_held1_changes1.plain_scoped.system': '9b9714a53b6ff6dd48bedf147b0bb3d42c3118c78c55b361be8ae01e70038907',
 'own1_held1_changes1.plain_scoped.message': '879926bdbfb2c82dfd32a805b33dc1ba61cb87fb563c4e989085576f3816fca0',
 'own1_held1_changes1.plain_scoped.schema': '4e1dcc4d8f840b212120488ea17fef5f13993300d90569c58377f48fbd35236f',
 'own1_held1_changes1.plain_scoped.context': '7dee4d04b913def10814edfea69b28421589caa6659cc74c6c49425d99e7fa35',
 'own1_held1_changes1.plain_scoped.ruled_key': 'use healing draught clean wound|held|marks|own',
 'own1_held1_changes1.chalk.system': '9b9714a53b6ff6dd48bedf147b0bb3d42c3118c78c55b361be8ae01e70038907',
 'own1_held1_changes1.chalk.message': '9ce648c26f7e2559d47874e4a1da2da84f6c52ed9192b8aa79d2e83e97ab1b17',
 'own1_held1_changes1.chalk.schema': '4e1dcc4d8f840b212120488ea17fef5f13993300d90569c58377f48fbd35236f',
 'own1_held1_changes1.chalk.context': '7dee4d04b913def10814edfea69b28421589caa6659cc74c6c49425d99e7fa35',
 'own1_held1_changes1.chalk.ruled_key': 'mark door with chalk|held|marks|own',
 'own1_held1_changes1.chalk_scoped.system': '9b9714a53b6ff6dd48bedf147b0bb3d42c3118c78c55b361be8ae01e70038907',
 'own1_held1_changes1.chalk_scoped.message': '4809a57fbd1a9ffadc8393a53efbe2a48fc1fd6223ee42451023c5399e269ff1',
 'own1_held1_changes1.chalk_scoped.schema': '4e1dcc4d8f840b212120488ea17fef5f13993300d90569c58377f48fbd35236f',
 'own1_held1_changes1.chalk_scoped.context': '7dee4d04b913def10814edfea69b28421589caa6659cc74c6c49425d99e7fa35',
 'own1_held1_changes1.chalk_scoped.ruled_key': 'mark door with chalk|held|marks|own',
 'home.held0.targets': ["r1 the King's Pass, to Ironvein",
                        "r2 the King's Road, to Willowmead",
                        'r3 the Old Quarry Road, to Greyhollow',
                        'r4 the Red Road, to Redstone',
                        'r5 the Salt Road, to Kelpmoor'],
 'home.held0.plain.system': '47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3',
 'home.held0.plain.message': '987e62b22bdd33803ce1312409a21c3040a778780a4aa33eeff283a8a04675a8',
 'home.held0.plain.schema': '29909a96cb0a12b73d8d7adce4aea24ddc3e7abef210d89f46fb3a55e2b8c9d7',
 'home.held0.plain.context': '539547ea90207829b2089303d0cc36c61343a589af1c6b2e76d764ba80dfa783',
 'home.held0.plain.ruled_key': 'use healing draught clean wound',
 'home.held0.plain_scoped.system': '47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3',
 'home.held0.plain_scoped.message': '28b247c9c2d78f8fd26c3ddc157f872011a922f2fc7ce1e09cc482c6517e07d4',
 'home.held0.plain_scoped.schema': '29909a96cb0a12b73d8d7adce4aea24ddc3e7abef210d89f46fb3a55e2b8c9d7',
 'home.held0.plain_scoped.context': '539547ea90207829b2089303d0cc36c61343a589af1c6b2e76d764ba80dfa783',
 'home.held0.plain_scoped.ruled_key': 'use healing draught clean wound',
 'home.held0.chalk.system': '47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3',
 'home.held0.chalk.message': '6499708e08f3fedb6650c9e8181b54ade3f59b5cd843b470024389a0487cb503',
 'home.held0.chalk.schema': '29909a96cb0a12b73d8d7adce4aea24ddc3e7abef210d89f46fb3a55e2b8c9d7',
 'home.held0.chalk.context': '539547ea90207829b2089303d0cc36c61343a589af1c6b2e76d764ba80dfa783',
 'home.held0.chalk.ruled_key': 'mark door with chalk',
 'home.held0.chalk_scoped.system': '47f387215d012e1a6e869064ee1b767b9fe7ab8958127bf990ea693f49ec48b3',
 'home.held0.chalk_scoped.message': 'edfff2cf419c19e7db9d4e9fe95a95a5adbe6059235da40c5b764fd6d9fab70d',
 'home.held0.chalk_scoped.schema': '29909a96cb0a12b73d8d7adce4aea24ddc3e7abef210d89f46fb3a55e2b8c9d7',
 'home.held0.chalk_scoped.context': '539547ea90207829b2089303d0cc36c61343a589af1c6b2e76d764ba80dfa783',
 'home.held0.chalk_scoped.ruled_key': 'mark door with chalk',
 'home.held1.targets': ['h1 copper longsword (worn: main hand)',
                        "r1 the King's Pass, to Ironvein",
                        "r2 the King's Road, to Willowmead",
                        'r3 the Old Quarry Road, to Greyhollow',
                        'r4 the Red Road, to Redstone',
                        'r5 the Salt Road, to Kelpmoor'],
 'home.held1.plain.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
 'home.held1.plain.message': 'fbedf691cdb1a6a5df9e491523b6bae67f913f22d982d383d7d174636c361c04',
 'home.held1.plain.schema': 'df853c1d4ab69537b4b9e6692760c8617b0e3142e07f20db7d119776caa9ef01',
 'home.held1.plain.context': 'c6a8e4153d78a58ec288016aed60ebd32c2adc4bed26a8c19614f4a12db9d90d',
 'home.held1.plain.ruled_key': 'use healing draught clean wound|held',
 'home.held1.plain_scoped.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
 'home.held1.plain_scoped.message': '257fa8ed4a0f861d6d2e6286d267cf1c11186d4d402cb0cd700aa8069016e185',
 'home.held1.plain_scoped.schema': 'df853c1d4ab69537b4b9e6692760c8617b0e3142e07f20db7d119776caa9ef01',
 'home.held1.plain_scoped.context': 'c6a8e4153d78a58ec288016aed60ebd32c2adc4bed26a8c19614f4a12db9d90d',
 'home.held1.plain_scoped.ruled_key': 'use healing draught clean wound|held',
 'home.held1.chalk.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
 'home.held1.chalk.message': '7707c1972fe04adc78bec034c6f266d3e0b6237938cb039000e46693b35143b1',
 'home.held1.chalk.schema': 'df853c1d4ab69537b4b9e6692760c8617b0e3142e07f20db7d119776caa9ef01',
 'home.held1.chalk.context': 'c6a8e4153d78a58ec288016aed60ebd32c2adc4bed26a8c19614f4a12db9d90d',
 'home.held1.chalk.ruled_key': 'mark door with chalk|held',
 'home.held1.chalk_scoped.system': '84e16310aead6c264e6ead4d3012ed42efcc6ee3bde26e95811ebb82190ce57a',
 'home.held1.chalk_scoped.message': '55717c32cbbe4f79f9577330a86ea05b471dd9540a9be98354308f01c440195e',
 'home.held1.chalk_scoped.schema': 'df853c1d4ab69537b4b9e6692760c8617b0e3142e07f20db7d119776caa9ef01',
 'home.held1.chalk_scoped.context': 'c6a8e4153d78a58ec288016aed60ebd32c2adc4bed26a8c19614f4a12db9d90d',
 'home.held1.chalk_scoped.ruled_key': 'mark door with chalk|held',
 'c1_only.targets': ['c1|person|h1|with|Bram Voss (guard), your companion',
                     "r1|road|kings_pass||the King's Pass, to Ironvein",
                     "r2|road|kings_road||the King's Road, to Willowmead",
                     'r3|road|old_quarry_road||the Old Quarry Road, to Greyhollow',
                     'r4|road|red_road||the Red Road, to Redstone',
                     'r5|road|salt_road||the Salt Road, to Kelpmoor'],
 'c1_only.page': ['Your action could not be settled. Nothing was spent or moved.'],
 'c1_only.told': [],
 'c1_only.unsettled': True,
 'o1_only.targets': ['o1|object|object:trading_square:chipped_cup|here|the chipped cup',
                     "r1|road|kings_pass||the King's Pass, to Ironvein",
                     "r2|road|kings_road||the King's Road, to Willowmead",
                     'r3|road|old_quarry_road||the Old Quarry Road, to Greyhollow',
                     'r4|road|red_road||the Red Road, to Redstone',
                     'r5|road|salt_road||the Salt Road, to Kelpmoor'],
 'o1_only.page': ['Your action could not be settled. Nothing was spent or moved.'],
 'o1_only.told': [],
 'o1_only.unsettled': True}


def own_things(ws, store, *, wolf=True, mount=True, room=True, camp=True):
    """Fang, the palfrey ridden, a room rented here and a plain camp standing here, as the freezes set them up."""
    p = ws.player
    if wolf:
        p.character.companions.append(Companion(id="fang", name="Fang", creature="wolf", kind="beast", source="test"))
    if mount:
        p.mounts, p.mount = [dict(PALFREY)], "palfrey"
    if room:
        p.room, p.room_until = p.location, ws.minutes + 600
    if camp:
        p.field = {**(p.field or {}), "camp": {"loc": p.location, "pos": None, "until": ws.minutes + 600, "plain": True}}
    store.save_player(p)


def freeze_game(name):
    """freeze896.py's own game, made as it was made (seed 3, the trading square, a pack, two key items, a spyglass in hand, a cup lying
    here, the yard gate, and Fang, the palfrey ridden, a room and a camp)."""
    g = simlib.campaign("own_rows_896_" + name, seed=3, location="trading_square")
    ws, store = g.scene, g.store
    ws.enter("trading_square")
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    c = ws.player.character
    for gid, q in {"healing_draught": 1, "rope": 2, "salt": 1, "torch": 1}.items():
        c.inventory.append(inv.make_good(gid, q))
    c.key_items.append(KeyItem(id="letter_orenna", name="Sealed letter to Orenna"))
    c.key_items.append(KeyItem(id="iron_key", name="an iron key"))
    own_things(ws, store)
    e = objects.make(store, ws.player.location, "a brass spyglass", minute=ws.minutes)
    objects.take(store, e, ws.acting, ws.minutes)
    objects.make(store, ws.player.location, "a chipped cup", minute=ws.minutes)
    with ws.operation("setup", "gate"):
        features.register(ws, "trading_square", "the yard gate", "gate", "a wooden yard gate", "known", "test")
    return g


def home_game(name):
    """The extra freeze's game at the character's home in Parth (home_parth), with Fang, the palfrey ridden, a room and a camp there."""
    g = simlib.campaign("own_rows_896_" + name, seed=3, location="trading_square")
    ws, store = g.scene, g.store
    ws.player.homes = {"parth": {"upgrades": []}}
    store.save_player(ws.player)
    ws.ensure_homes()
    ws.enter("home_parth")
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    own_things(ws, store)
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
        raise LLMError("f896 frozen")
    with patch("llm.gateway.generate", fake):
        out = act.ask(ws, ws.acting, T, words, text, scoped=scoped)
    return out, got


def asks_match(ws, T, prefix, table, label):
    """The targets, and each of the two lines plain and scoped: the request's four parts and the kept key, against a freeze's table."""
    check(f"{label}: the targets are the freeze's", T.lines() == table[f"{prefix}.targets"], T.lines())
    check(f"{label}: no row of kind animal or own_place", not [t for t in T.rows if t.kind in OWN_KINDS], T.lines())
    for name, (words, text) in LINES.items():
        for scoped in (False, True):
            tag = f"{prefix}.{name}{'_scoped' if scoped else ''}"
            out, got = sent(ws, T, words, text, scoped)
            now = {p: sha(got.get(p, "")) for p in ("system", "message", "schema", "context")}
            want = {p: table[f"{tag}.{p}"] for p in now}
            check(f"{label}, {tag}: the instructions, the message, the grammar and the context are byte for byte the freeze's",
                  out is None and now == want, {p: now[p][:12] for p in now if now[p] != want[p]})
            check(f"{label}, {tag}: the kept key is the freeze's", act.ruled_key(ws, ws.acting, text) == table[f"{tag}.ruled_key"],
                  act.ruled_key(ws, ws.acting, text))


# ---------------------------------------------------------------- the game and one line's act
def game(name, *, at="trading_square", wolf=True, mount=False, room=False, camp=False, home=False, hire=False, guard=False):
    """A fresh game (seed 3), at `at` (home: the character's own home in Parth, entered), with what is theirs set up: Fang (wolf), the
    palfrey ridden (mount), a room rented here (room), a plain camp standing here (camp), Bram Voss hired (hire); a guard here (guard)."""
    g = simlib.campaign("own_rows_896_" + name, seed=3, location="trading_square")
    ws, store = g.scene, g.store
    if home:
        ws.player.homes = {"parth": {"upgrades": []}}
        store.save_player(ws.player)
        ws.ensure_homes()
        at = "home_parth"
    ws.enter(at)
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
    simlib.notes_seen(ws)
    own_things(ws, store, wolf=wolf, mount=mount, room=room, camp=camp)
    if hire:
        ws.player.party = [dict(BRAM)]
        store.save_player(ws.player)
    C = types.SimpleNamespace(g=g, ws=ws, store=store, told=[], guard=None)
    if guard:
        C.guard = NPC(id="wren896", name="Wren Hollis", people="human", role="guard", location=at, traits=[], trust=50)
        store.save_npc(C.guard)
        ws.present = [*ws.present, C.guard]
    ws.narrate = lambda event, text="": C.told.append(str(event))
    return C


def rows_of(ws, who=None):
    T = targets.targets_for(ws, who or ws.acting)
    return T, [(t.code, t.kind, t.ref, t.state, t.line) for t in T.rows if t.kind in OWN_KINDS]


def code(C, prefix, who=None):
    """The code of the acting character's row whose ref begins with `prefix` ("companion:", "mount:", "camp:"...); before the build,
    a code no row has, so a ruling naming it fails as an unknown code does."""
    T = targets.targets_for(C.ws, who or C.ws.acting)
    return next((t.code for t in T.rows if t.ref.startswith(prefix)), "a9" if prefix in ("companion:", "mount:", "summon:") else "y9")


def run(C, text, ruling, *, actor=None, roll=None, said=None):
    """One line's other step in its own operation, through ws.on_other as own_claims_895 drives it (or, with `actor`, act.act for that
    character). What it returns: the page, the narrator's words, what was made (the turn's made rows, people now here, parts of the
    place, things lying here, things in hand), the act rulings asked, the dice drawn, the minutes, the step's flags, the turn's rows."""
    ws, store = C.ws, C.store
    stub.act_ruling = {**BASE, **ruling}
    said = said or text.rstrip(".")
    step = ActionIntent(kind="other", summary=said)
    ws.plan_now, ws.step, ws.halted = [step], step, False
    who = actor or ws.acting
    place = ws.player_of(who).location
    lying0 = {o.ref for o in objects.here(store, place, ws.minutes)}
    parts0 = {e.ref for e in features.here(store, place)}
    people0 = {n.id for n in ws.present}
    hand0 = sorted(e.name for e in objects.carried(store, who))
    asked = stub.calls.get("ActRuling", 0)
    k, t0, m0 = len(shown), len(C.told), ws.minutes
    dice = []
    real_roll = checks.roll

    def rolled(*a, **kw):
        dice.append(1)
        return (roll, 1) if roll else real_roll(*a, **kw)
    ledger.begin()
    with patch("engine.checks.roll", rolled):
        with ws.operation("action:other", text):
            if actor:
                act.act(ws, actor, said, text)
            else:
                ws.on_other(step, text)
    turn = ledger.this_turn()
    made = ([r.get("name") or r.get("say") for r in turn if r.get("kind") == "made"]
            + [n.id for n in ws.present if n.id not in people0]
            + [e.name for e in features.here(store, place) if e.ref not in parts0]
            + [o.name for o in objects.here(store, place, ws.minutes) if o.ref not in lying0]
            + [x for x in sorted(e.name for e in objects.carried(store, who)) if x not in hand0])
    return types.SimpleNamespace(
        page=[t for kind, t in shown[k:] if kind != "narrate"], told=" ".join(C.told[t0:]), made=made,
        asked=stub.calls.get("ActRuling", 0) - asked, dice=len(dice), minutes=ws.minutes - m0,
        unsettled=getattr(step, "_improv_unsettled", False), personal=getattr(step, "_improv_personal", False), rows=turn)


def stands(r, words):
    """Stood on what is theirs alone: no line of its own on the page, the narrator told the step's own words and that nothing lasting is
    different, nothing made, no die drawn, the success's minutes, the step private and not unsettled."""
    return (r.page == [] and f"the attempt to {words} WORKS" in r.told and "Nothing lasting is different." in r.told and not r.made
            and r.dice == 0 and r.minutes == int(act.A["success_minutes"]) and r.personal and not r.unsettled
            and "THE GAME HAS NOT DECIDED YET" not in r.told)


def unsettled(r):
    """As today: "could not be settled", nothing made, the step unsettled."""
    return r.page == [UNSETTLED] and not r.made and r.unsettled and "WORKS" not in r.told


# ---------------------------------------------------------------- the key off: byte for byte as before f896
def frozen():
    g = freeze_game("freeze")
    ws = g.scene
    check("Ruling.model_json_schema() (the road's pressing-on grammar) is byte for byte the freeze's",
          sha(json.dumps(Ruling.model_json_schema(), sort_keys=True, default=str)) == FREEZE["Ruling_schema"])
    for rows in (None, False):
        for held, changes in ((False, False), (True, False), (True, True)):
            key = f"held{int(held)}_changes{int(changes)}"
            with keyed(rows, held, changes, False):
                asks_match(ws, targets.targets_for(ws, ws.acting), key, FREEZE, f"own_rows {'unset' if rows is None else 'off'}, {key}")
        for changes in (False, True):                # (f896) own_claims on with own_rows off is as f895 left it
            key = f"own1_held1_changes{int(changes)}"
            with keyed(rows, True, changes, True):
                asks_match(ws, targets.targets_for(ws, ws.acting), key, EXTRA, f"own_rows {'unset' if rows is None else 'off'}, {key}")
    with keyed(True, False, False, False):           # (f896) the key on adds the rows and the key's mark, and nothing else
        T = targets.targets_for(ws, ws.acting)
        bare = targets.Targets([t for t in T.rows if t.kind not in OWN_KINDS])
        check("own_rows on: the freeze's targets with the rows of what is theirs put in after the c rows, nothing else moved",
              bare.lines() == FREEZE["held0_changes0.targets"] and [t.kind for t in T.rows][:4] == ["animal", "animal", "own_place", "own_place"],
              T.lines())
        _, got = sent(ws, bare, *LINES["chalk"], False)
        check("...and asked on the targets without those rows, the request is the freeze's byte for byte",
              {p: sha(got.get(p, "")) for p in ("system", "message", "schema", "context")}
              == {p: FREEZE[f"held0_changes0.chalk.{p}"] for p in ("system", "message", "schema", "context")})
        check("...and the kept key carries '|own_rows' after the key off's", act.ruled_key(ws, ws.acting, LINES["chalk"][1])
              == FREEZE["held0_changes0.chalk.ruled_key"] + "|own_rows", act.ruled_key(ws, ws.acting, LINES["chalk"][1]))
    g.close()
    for rows in (None, False):
        g = home_game(f"home_{rows}")
        ws = g.scene
        for held in (False, True):
            with keyed(rows, held, False, False):
                asks_match(ws, targets.targets_for(ws, ws.acting), f"home.held{int(held)}", EXTRA,
                           f"own_rows {'unset' if rows is None else 'off'}, at home, held_codes {'on' if held else 'off'}")
        g.close()


def frozen_outcomes():
    """A c1-only act and an o1-only act with the keys off: page, narrator, the step unsettled and the targets as the freeze has them."""
    for rows in (None, False):
        for name, text, ruling, setup in (("c1_only", "I send Bram Voss to fetch water.", {"uses": ["c1"]}, "hire"),
                                          ("o1_only", "I polish the chipped cup.", {"uses": ["o1"]}, "cup")):
            with keyed(rows):
                g = simlib.campaign(f"own_rows_896_{name}_{rows}", seed=3, location="trading_square")
                ws, store = g.scene, g.store
                ws.enter("trading_square")
                store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
                simlib.notes_seen(ws)
                own_things(ws, store)
                if setup == "hire":
                    ws.player.party = [dict(BRAM)]
                    store.save_player(ws.player)
                else:
                    with ws.operation("setup", "cup"):
                        objects.make(store, ws.player.location, "a chipped cup", minute=ws.minutes)
                C = types.SimpleNamespace(g=g, ws=ws, store=store, told=[])
                ws.narrate = lambda event, text="", C=C: C.told.append(str(event))
                k = len(shown)
                stub.act_ruling = {**BASE, **ruling}
                step = ActionIntent(kind="other", summary=text.rstrip("."))
                ws.plan_now, ws.step, ws.halted = [step], step, False
                ledger.begin()
                with ws.operation("action:other", text):
                    ws.on_other(step, text)
                T = targets.targets_for(ws, ws.acting)
                got = {"targets": [f"{t.code}|{t.kind}|{t.ref}|{t.state}|{t.line}" for t in T.rows],
                       "page": [t for kind, t in shown[k:] if kind != "narrate"], "told": C.told,
                       "unsettled": bool(getattr(step, "_improv_unsettled", False))}
                want = {p: EXTRA[f"{name}.{p}"] for p in got}
                check(f"own_rows {'unset' if rows is None else 'off'}: a {name.replace('_', ' ')} act ('{text}') ends as the freeze's: "
                      f"{want['page']}", got == want, {p: got[p] for p in got if got[p] != want[p]})
                g.close()


# ---------------------------------------------------------------- the rows, by the acting character's id
def rows():
    with keyed(True):
        C = game("rows", mount=True, room=True, camp=True, hire=True)
        ws = C.ws
        T, mine = rows_of(ws)
        me = ws.acting
        check("Fang, the palfrey ridden on the square, a room rented here and a camp standing here: two a rows and two y rows, by the "
              "plan's lines, refs and states",
              mine == [("a1", "animal", f"companion:{me}/fang", "here", "Fang (your wolf)"),
                       ("a2", "animal", "mount:palfrey", "ridden", "the gentle palfrey (the mount you ride)"),
                       ("y1", "own_place", "room:trading_square", f"until:{ws.player.room_until}", "your rented room"),
                       ("y2", "own_place", "camp:trading_square", f"until:{ws.player.field['camp']['until']}", "your camp (standing)")],
              mine)
        kinds = [t.kind for t in T.rows]
        check("...right after the c rows and before the parts of the place, the things and the roads",
              kinds[:5] == ["person", "animal", "animal", "own_place", "own_place"] and T.rows[0].code == "c1"
              and all(k not in OWN_KINDS for k in kinds[5:]), [f"{t.code} {t.kind}" for t in T.rows])
        with keyed(False):
            check("...and with the key off, none of them", not rows_of(ws)[1], rows_of(ws)[1])
        C.g.close()

    with keyed(True):                               # (f896) R3: a tamed creature's name is its creature's: no second "(spider)"
        C = game("tamed", wolf=False)
        C.ws.player.character.companions.append(Companion(id="spider_x1", name="Giant Wolf Spider", creature="giant_wolf_spider",
                                                          kind="beast", source="tamed"))
        C.ws.player.character.companions.append(Companion(id="nameless", name="Moss", creature="", kind="plant", source="test"))
        C.store.save_player(C.ws.player)
        check("a tamed animal named by its creature reads '(your animal companion)'; one of no creature the same",
              [x[4] for x in rows_of(C.ws)[1]] == ["Giant Wolf Spider (your animal companion)", "Moss (your animal companion)"],
              rows_of(C.ws)[1])
        C.g.close()

    def none_for(label, setup, **kw):
        with keyed(True):
            C = game("none_" + re.sub(r"[^a-z]+", "_", label.lower())[:30], **kw)
            setup(C.ws)
            C.store.save_player(C.ws.player)
            got = rows_of(C.ws)[1]
            check(f"no row for {label}", not got, got)
            C.g.close()

    def fallen(ws):
        ws.player.character.companions[0].fallen = True

    def dead(ws):
        ws.player.character.companions[0].dead = True

    def away(ws):
        ws.player.character.companions[0].station = ("tilted_plough", "")

    def not_ridden(ws):
        ws.player.mount = ""

    def run_out(ws):
        ws.player.room_until = ws.minutes

    def rented_elsewhere(ws):
        ws.player.room = "tilted_plough"

    def struck(ws):
        ws.player.field.pop("camp", None)

    def camp_past(ws):
        ws.player.field["camp"]["until"] = ws.minutes

    def camp_elsewhere(ws):
        ws.player.field["camp"]["loc"] = "tilted_plough"

    def ruined(ws):
        ws.player.homes["parth"]["ruined"] = True

    none_for("a fallen animal", fallen)
    none_for("a dead animal", dead)
    none_for("an animal stationed away", away)
    none_for("a mount owned and not ridden", not_ridden, wolf=False, mount=True)
    none_for("a mount ridden in an inn (the Tilted Plough)", lambda ws: None, wolf=False, mount=True, at="tilted_plough")
    none_for("a room run out", run_out, wolf=False, room=True)
    none_for("a room rented at another inn", rented_elsewhere, wolf=False, room=True)
    none_for("a camp struck", struck, wolf=False, camp=True)
    none_for("a camp whose time is up", camp_past, wolf=False, camp=True)
    none_for("a camp elsewhere", camp_elsewhere, wolf=False, camp=True)
    none_for("a ruined home", ruined, wolf=False, home=True)

    with keyed(True):                               # (f896) a delve: the mount never; the camp by the chamber it was made in
        C = game("delve", wolf=False, mount=True, camp=True)
        ws = C.ws
        ws.player.delve = {"dungeon": "d896", "floor": 1, "chamber": 2, "rest": 0}
        ws.player.field["camp"]["pos"] = [1, 3]
        C.store.save_player(ws.player)
        check("in a delve: no row for the mount ridden, none for a camp made in another chamber", not rows_of(ws)[1], rows_of(ws)[1])
        ws.player.field["camp"]["pos"] = [1, 2]
        C.store.save_player(ws.player)
        check("...and the camp made in this chamber of the delve shown",
              [x[2] for x in rows_of(ws)[1]] == ["camp:trading_square"], rows_of(ws)[1])
        ws.player.delve = None
        ws.player.field["camp"]["pos"] = None
        C.store.save_player(ws.player)
        check("...out of the delve, a camp with no position (made outside one) shown, and the mount with it",
              [x[2] for x in rows_of(ws)[1]] == ["mount:palfrey", "camp:trading_square"], rows_of(ws)[1])
        C.g.close()

    with keyed(True):
        C = game("home", wolf=False, home=True)
        check("at their home in Parth: 'your home', its ref the place's and state home; no mount row there (a home is roofed)",
              rows_of(C.ws)[1] == [("y1", "own_place", "home:home_parth", "home", "your home")], rows_of(C.ws)[1])
        C.ws.player.homes = {"redstone": {"upgrades": []}}
        C.store.save_player(C.ws.player)
        check("...and none at home_parth for a character whose home is in another town", not rows_of(C.ws)[1], rows_of(C.ws)[1])
        C.g.close()


def bound_summon():
    with keyed(True):
        g = simlib.campaign("own_rows_896_summoner", cls="summoner", seed=7, location="parth")
        ws = g.scene
        ws.enter("parth")
        c = ws.player.character
        ability = next(a for a in c.actives if a.id == c.bound_summon)
        name = ability.summoned.name if ability.summoned else ability.name
        got = rows_of(ws)[1]
        summon = [x for x in got if x[2].startswith("summon:")]
        check("a summoner's bound summon: a row of kind animal, named by the summon's own name as the game shows it (S1: 'Stone Warden', "
              "never its spell's 'Call the Warden'), ref summon:<ability id>, state bound",
              name == "Stone Warden" and ability.name != name
              and summon == [(summon[0][0] if summon else "", "animal", f"summon:{ability.id}", "bound", f"{name} (your bound summon)")], got)
        made, ability.summoned = ability.summoned, None
        check("...and by its spell's name only when the spell names no summon",
              [x[4] for x in rows_of(ws)[1] if x[2].startswith("summon:")] == [f"{ability.name} (your bound summon)"], rows_of(ws)[1])
        ability.summoned = made
        c.bound_broken = True
        ws.store.save_player(ws.player)
        check("...and none once the bound summon is broken", not [x for x in rows_of(ws)[1] if x[2].startswith("summon:")], rows_of(ws)[1])
        c.bound_broken, c.bound_summon = False, "no_such_spell"
        ws.store.save_player(ws.player)
        check("...nor when its spell is no longer theirs", not [x for x in rows_of(ws)[1] if x[2].startswith("summon:")], rows_of(ws)[1])
        g.close()


def second_character():
    with keyed(True):
        C = game("second", mount=True, camp=True)
        ws, store = C.ws, C.store
        ash = Companion(id="ash", name="Ash", creature="wolf", kind="beast", source="test")
        other = simlib.stood_beside(ws, "pc2", location=ws.player.location, mounts=[], mount="", field={}, room=ws.player.location,
                                    room_until=ws.minutes + 300)
        other.character.companions = [ash]
        T2, theirs = rows_of(ws, "pc2")
        check("a second character's rows are theirs, read by their id: their wolf and their room, never the host's Fang, palfrey or camp",
              theirs == [("a1", "animal", "companion:pc2/ash", "here", "Ash (your wolf)"),
                         ("y1", "own_place", f"room:{ws.player.location}", f"until:{ws.minutes + 300}", "your rented room")], theirs)
        host = rows_of(ws)[1]
        check("...and the host's are the host's: Fang, the palfrey and the camp, no room", [x[2] for x in host]
              == [f"companion:{ws.acting}/fang", "mount:palfrey", f"camp:{ws.player.location}"], host)
        r = run(C, "I whistle for my wolf.", {"uses": [code(C, "companion:", "pc2")]}, actor="pc2")
        check("...their act on their own wolf stands, by their id", stands(r, "whistle for my wolf") and other.character.companions[0].active
              and [x.name for x in ws.player.character.companions] == ["Fang"], (r.page, r.told[-300:], r.made))
        del ws.player_of
        C.g.close()


# ---------------------------------------------------------------- the plan's table, with a stubbed ruling naming the code
def table():
    def one(label, text, ruling_of, words, *, kw=None, after=None):
        with keyed(True):
            C = game("t_" + re.sub(r"[^a-z]+", "_", text.lower())[:28], **(kw or {}))
            r = run(C, text, ruling_of(C))
            check(f"'{text}' ({label}): stands, the narrator told '{words}', no line of its own, nothing made, the step private",
                  stands(r, words), (r.page, r.told[-400:], r.made, r.dice, r.minutes, r.personal, r.unsettled))
            if after:
                after(C, r)
            C.g.close()

    one("Fang here", "I whistle for my wolf.", lambda C: {"uses": [code(C, "companion:")]}, "whistle for my wolf")
    one("Fang here", "I scratch Fang behind the ears.", lambda C: {"uses": [code(C, "companion:")]}, "scratch Fang behind the ears")
    one("the palfrey ridden, on the square", "I pat my horse's neck.", lambda C: {"uses": [code(C, "mount:")]}, "pat my horse's neck",
        kw={"wolf": False, "mount": True})

    def kept_fang(C, r):
        f = C.ws.player.character.companions[0]
        check("...Fang still with them, active and stationed nowhere else (what sends him away is the next feature's, Q65)",
              f.active and not f.station, f)
    one("Fang here", "I send Fang ahead to scout the trail.", lambda C: {"uses": [code(C, "companion:")]},
        "send Fang ahead to scout the trail", after=kept_fang)

    def kept_camp(C, r):
        check("...the camp still standing (Q65)", (C.ws.player.field or {}).get("camp", {}).get("loc") == C.ws.player.location)
    one("a camp here", "I break camp.", lambda C: {"uses": [code(C, "camp:")]}, "break camp", kw={"wolf": False, "camp": True},
        after=kept_camp)

    def kept_room(C, r):
        check("...the room still theirs (Q65)", C.ws.player.room == C.ws.player.location and C.ws.player.room_until > C.ws.minutes)
    one("a room here", "I give up my room.", lambda C: {"uses": [code(C, "room:")]}, "give up my room", kw={"wolf": False, "room": True},
        after=kept_room)

    def kept_home(C, r):
        check("...the home as it was (Q65)", C.ws.player.homes == {"parth": {"upgrades": []}}, C.ws.player.homes)
    one("at home", "I lock up my house.", lambda C: {"uses": [code(C, "home:")]}, "lock up my house", kw={"wolf": False, "home": True},
        after=kept_home)

    with keyed(True):                               # (f896) the sit row: c201's own moment first, as for any sit
        C = game("t_sit", wolf=False, camp=True)
        r = run(C, "I sit by my campfire.", {"uses": [code(C, "camp:")]})
        check("'I sit by my campfire.' (a camp here, its row named): c201's own 'sit', its act_done line, nothing made, as any sit today",
              any(x.format(what="you sit") in r.page for x in ACT_DONE) and "the attempt to sit WORKS" in r.told and not r.made
              and not r.unsettled, (r.page, r.told[-300:]))
        C.g.close()
    with keyed(True):                               # (f896) the rest row: a rest, before any ruling
        C = game("t_rest", wolf=False, room=True)
        r = run(C, "I lie down in my room.", {"uses": [code(C, "room:")]})
        check("'I lie down in my room.' (a room here): a rest, no act ruling asked", r.asked == 0, (r.asked, r.page[:3]))
        C.g.close()

    with keyed(True):                               # (f896) H3: rolled, its fail breaking, nothing lying here to bear it
        C = game("t_rolled_fail", wolf=False, mount=True)
        r = run(C, "I stand on my horse's saddle to reach the ledge.", {**ROLLED, "uses": [code(C, "mount:")]}, roll="failure")
        check("'I stand on my horse's saddle to reach the ledge.' rolled, its fail object_breaks, failed: it fails as time lost (held_fallback_fail),"
              " nothing told broken, never 'could not be settled'",
              r.dice == 1 and r.minutes == int(act.A["fails"][act.A["held_fallback_fail"]]["minutes"])
              and act.A["fails"][act.A["held_fallback_fail"]]["text"] in r.told and "breaks." not in r.told and UNSETTLED not in r.page
              and not r.made and not r.unsettled, (r.page, r.told[-400:], r.minutes, r.dice))
        C.g.close()
    with keyed(True):
        C = game("t_rolled_ok", wolf=False, mount=True)
        r = run(C, "I stand on my horse's saddle to reach the ledge.", {**ROLLED, "uses": [code(C, "mount:")]}, roll="success")
        check("...and succeeded: the roll as today, its subject the step's own words, no page line but the attempt's, nothing made",
              r.dice == 1 and "the attempt to stand on my horse's saddle to reach the ledge WORKS" in r.told
              and r.page == ["Attempt: success"] and not r.made and r.personal and not r.unsettled, (r.page, r.told[-400:]))
        C.g.close()

    def as_today(label, text, ruling_of, kw, want_told=""):
        outs = []
        for rows_on in (False, True):
            with keyed(rows_on):
                C = game(f"t_today_{int(rows_on)}_" + re.sub(r"[^a-z]+", "_", label.lower())[:24], **kw)
                outs.append(run(C, text, ruling_of(C)))
                C.g.close()
        off, on = outs
        check(f"'{text}' ({label}): as today, 'could not be settled', nothing made" + (f", the narrator told '{want_told}'" if want_told else ""),
              unsettled(on) and (want_told in on.told if want_told else True), (on.page, on.told[-300:], on.made))
        return off, on

    off, on = as_today("Bram, a hire, alone (c1)", "I send Bram Voss to fetch water.", lambda C: {"uses": ["c1"]}, {"wolf": False, "hire": True})
    check("...the same page with the key off and on", off.page == on.page and off.told == on.told, (off.page, on.page))
    as_today("Bram beside Fang's row", "I send Bram and Fang for water.", lambda C: {"uses": ["c1", code(C, "companion:")]}, {"hire": True})
    as_today("Fang's row beside a person here", "I set my wolf on the guard.", lambda C: {"uses": [code(C, "companion:"), "p1"]},
             {"guard": True})
    as_today("a change aimed at Fang's row, dropped", "I hide my wolf behind the stall.",
             lambda C: {"uses": [code(C, "companion:")], "changes": [{"target": code(C, "companion:"), "becomes": "hidden_here",
                                                                       "because": "skill"}]}, {}, "WHAT DID NOT HAPPEN")
    as_today("a change aimed at the camp's row, dropped", "I stamp out my campfire.",
             lambda C: {"uses": [code(C, "camp:")], "changes": [{"target": code(C, "camp:"), "becomes": "destroyed", "because": "force"}]},
             {"wolf": False, "camp": True}, "your camp: destroyed")
    as_today("S5: every use Fang's row, a change on the guard here dropped", "I set my wolf on the guard.",
             lambda C: {"uses": [code(C, "companion:")], "changes": [{"target": "p1", "becomes": "flees", "because": "force"}]},
             {"guard": True}, "flees")

    with keyed(True):                               # (f896) M4: a row and a need for the same thing: a stranger beside him, as named
        C = game("t_row_and_need")
        r = run(C, "I whistle for my wolf.", {"uses": [code(C, "companion:")], "needs": [{"kind": "person", "name": "my wolf",
                                                                                          "what": "a grey wolf", "where": ""}]})
        check("Fang's row and a need 'my wolf' both named: the need is made as before (f898's to resolve), and the act stands on it",
              bool(r.made) and "THE WORLD NOW HOLDS" in r.told and not r.unsettled, (r.made, r.page))
        C.g.close()

    with keyed(True):                               # (f896) a mount ridden in an inn has no row: a need for it is made as today
        C = game("t_inn", wolf=False, mount=True, at="tilted_plough")
        T, theirs = rows_of(C.ws)
        check("'I pat my horse's neck.' in an inn (the Tilted Plough): no row for the palfrey there (f898's until then)", not theirs, theirs)
        C.g.close()


# ---------------------------------------------------------------- own_mount_places: every maker's types
def mount_places():
    from engine import discovery, dungeons, property as prop, roads
    import yaml
    from world.loader import Place
    from llm.contracts import DiscoveryProposal
    world_types = {p.get("type") for p in yaml.safe_load((ROOT / "data/world/places.yaml").read_text(encoding="utf-8"))}
    found = set(discovery.X["safe_types"]) | set(discovery.X["wild_types"])
    made = world_types | found | {getattr(roads, "STOP_TYPE", None), getattr(dungeons, "ENTRANCE_TYPE", None), getattr(prop, "HOME_TYPE", None)}
    listed = act.A.get("own_mount_places")
    check("the road stop's, a dungeon's and a home's types are their makers' named constants: road, dungeon, home",
          (getattr(roads, "STOP_TYPE", None), getattr(dungeons, "ENTRANCE_TYPE", None), getattr(prop, "HOME_TYPE", None))
          == ("road", "dungeon", "home"))
    check("act.yaml own_mount_places: a list, every type one some maker makes (data/world's places, explore.yaml's finds, the road stop, "
          "a dungeon, a home)", isinstance(listed, list) and listed and set(listed) <= made - {None}, (listed, sorted(made - {None})))
    check("...the open ones in (the roads, the square, the fields, a ford, a grove, the forest), the roofed and underground out (an inn, a "
          "shop, a temple, a guild hall, the palace, underground, a dungeon, a home, a cave)",
          isinstance(listed, list) and {"road", "square", "fields", "ford", "grove", "forest", "town", "city"} <= set(listed)
          and not {"inn", "shop", "temple", "guild", "palace", "underground", "dungeon", "home", "cave", "workshop"} & set(listed), listed)
    with keyed(True):
        C = game("road_stop", wolf=False, mount=True)
        ws = C.ws
        stop = roads.make_stop(ws.world, "parth", "willowmead", 0.5, 480, "x", "", "the way")
        check("roads.make_stop's place is of the road stop's type", stop["place"]["type"] == getattr(roads, "STOP_TYPE", None), stop["place"]["type"])
        ws.world.add_place(Place(**stop["place"]))
        ws.player.location = stop["id"]
        C.store.save_player(ws.player)
        check("a mount ridden on a road stop has its row", [x[2] for x in rows_of(ws)[1]] == ["mount:palfrey"], rows_of(ws)[1])
        prop_ = DiscoveryProposal.model_construct(found=True, kind="place", name="the Willow Ford", place_type="ford",
                                                  description="A shallow ford under willows.", to="", residents=[], news="")
        place = discovery.make_place(ws.world, "parth", prop_, random.Random(1), ws.minutes)
        ws.world.add_place(Place(**place["place"]))
        ws.player.location = place["place"]["id"]
        C.store.save_player(ws.player)
        check("...and at a ford a search found", [x[2] for x in rows_of(ws)[1]] == ["mount:palfrey"], (place["place"]["type"], rows_of(ws)[1]))
        d = {"entrance": "dng_896", "name": "the Pit", "place": "parth", "theme": "crypt"}
        entrance = dungeons.entrance_place(d, ws.world)
        check("dungeons.entrance_place is of the dungeon's type", entrance.type == getattr(dungeons, "ENTRANCE_TYPE", None), entrance.type)
        ws.world.add_place(entrance)
        ws.player.location = entrance.id
        C.store.save_player(ws.player)
        check("...and none at a dungeon's own place", not rows_of(ws)[1], rows_of(ws)[1])
        for at, row in (("tidepool_caves", False), ("leviathan_trench", False), ("heartroot_sanctum", False), ("tempest_throne", False),
                        ("wreck_coast", True), ("stormbreak_cape", True), ("grey_mountains", True)):
            ws.player.location = at
            C.store.save_player(ws.player)
            got = [x[2] for x in rows_of(ws)[1]]
            check(f"S2: at {at} ({ws.world.places[at].type}): " + ("the mount's row" if row else "no mount row (act.yaml own_mount_not_at)"),
                  got == (["mount:palfrey"] if row else []), got)
        ws.player.location = "trading_square"
        C.store.save_player(ws.player)
        C.g.close()
    import yaml as _yaml
    ids = {p["id"] for p in _yaml.safe_load((ROOT / "data/world/places.yaml").read_text(encoding="utf-8"))}
    not_at = act.A.get("own_mount_not_at")
    check("act.yaml own_mount_not_at: data/world's place ids, the Tidepool Caves, the Leviathan Trench, the Heartroot Sanctum and the "
          "Tempest Throne among them, none twice", isinstance(not_at, list) and set(not_at) <= ids and len(set(not_at)) == len(not_at)
          and {"tidepool_caves", "leviathan_trench", "heartroot_sanctum", "tempest_throne"} <= set(not_at), not_at)
    g = simlib.campaign("own_rows_896_home_type", seed=3, location="trading_square")
    g.scene.player.homes = {"parth": {"upgrades": []}}
    g.scene.ensure_homes()
    check("property.register puts a home on the map of the home's type", g.scene.world.places["home_parth"].type == getattr(prop, "HOME_TYPE", None))
    g.close()


# ---------------------------------------------------------------- the grammar, the kept rulings, one line through play
def grammar():
    with keyed(True):
        C = game("grammar", mount=True, room=True, camp=True)
        ws = C.ws
        T = targets.targets_for(ws, ws.acting)
        own = [t.code for t in T.rows if t.kind in OWN_KINDS]
        schema = act.shape(ws, T).model_json_schema()
        yes = schema["anyOf"][0]["properties"]
        aimed = {c for v in (yes["changes"]["items"].get("anyOf") or []) for c in v["properties"]["target"]["enum"]}
        check("the grammar offers no change on a row of theirs, and takes their codes in uses", len(own) == 4 and not aimed & set(own)
              and set(own) <= set(yes["uses"]["items"]["enum"]), (own, sorted(aimed), yes["uses"]["items"].get("enum")))
        check("changes.yaml kinds: animal and own_place, on which no change lands; changes.yaml checks clean",
              set(OWN_KINDS) <= set(targets.CH["kinds"]) and not any(targets.lands_on(w, k) for w in targets.CH["changes"] for k in OWN_KINDS)
              and targets.problems() == [], (targets.CH["kinds"], targets.problems()))
        C.g.close()


def kept_rulings():
    with keyed(True):
        C = game("kept")
        text = "I whistle for my wolf."
        r1 = run(C, text, {"uses": [code(C, "companion:")]})
        r2 = run(C, text, {"uses": ["a9"]})
        check("the same line again: the kept ruling, no model call, the same answer", r1.asked == 1 and r2.asked == 0
              and stands(r2, "whistle for my wolf"), (r1.asked, r2.asked, r2.page, r2.told[-200:]))
        C.ws.player.character.companions[0].fallen = True
        C.store.save_player(C.ws.player)
        r3 = run(C, text, {"uses": []})
        check("...Fang fallen between: his row gone, the ruling asked again", r3.asked == 1, r3.asked)
        C.g.close()


def through_play():
    with keyed(True):
        C = game("play")
        ws, store = C.ws, C.store
        del ws.narrate
        text = "I whistle for my wolf."
        stub.plan = [dict(kind="other", summary="whistle for my wolf")]
        stub.act_ruling = {**BASE, "uses": [code(C, "companion:")]}
        k = len(shown)
        asked = stub.calls.get("ActRuling", 0)
        people = {n.id for n in ws.present}
        rid = "rows896play"
        assert store.input_outcomes.reserve(ws.acting, rid, text) == "accepted"
        ws.play(AcceptedInput(text, rid, text))
        stub.plan = [{"kind": "look"}]
        page = [t for kind, t in shown[k:] if kind != "narrate"]
        check("through ws.play (the ruling asked outside the operation, which runs again): asked once, it stands, no stranger made",
              stub.calls.get("ActRuling", 0) - asked == 1 and UNSETTLED not in page and not ({n.id for n in ws.present} - people)
              and "THE GAME HAS NOT DECIDED YET" not in " ".join(t for _, t in shown[k:]),
              (page, stub.calls.get("ActRuling", 0) - asked))
        C.g.close()


# ---------------------------------------------------------------- the data and the startup checks
def data():
    text = (ROOT / "data/rules/act.yaml").read_text(encoding="utf-8")
    check("act.yaml: own_rows ships off, in the data file", SHIPPED["own_rows"] is False and "\nown_rows: false" in text, SHIPPED)
    check("act.yaml checks clean", act.problems() == [], act.problems())
    for k, broken in (("own_rows", "yes"), ("own_rows", 1), ("own_mount_places", "road"), ("own_mount_places", []),
                      ("own_mount_places", ["road", "road"]), ("own_mount_places", ["road", "the moon"]), ("own_mount_places", ["Road"]),
                      ("own_mount_not_at", "tidepool_caves"), ("own_mount_not_at", ["tidepool_caves", "tidepool_caves"]),
                      ("own_mount_not_at", ["no_such_place"]), ("own_mount_not_at", [3])):
        with patch.dict(act.A, {k: broken}):
            found = [x for x in act.problems() if k in x]
        check(f"act.yaml {k}: refused at startup when malformed ({broken!r})", bool(found), act.problems())
    for k in ("own_rows", "own_mount_places", "own_mount_not_at"):
        had = act.A.pop(k, None)
        try:
            found = [x for x in act.problems() if k in x]
        finally:
            if had is not None:
                act.A[k] = had
        check(f"act.yaml {k}: refused at startup when missing", bool(found))
    from tools import ruling_eval as R
    path = ROOT / "data" / "replay" / "held_cases.yaml"
    cases = R.load(path)
    mine = [c for c in cases if c.get("from") == "f896"]
    theirs = [c for c in mine if c.get("theirs") not in (None, "place")]
    place = [c for c in mine if c.get("theirs") == "place"]
    check("held_cases.yaml: the f896 cases, about ten naming what is theirs (an animal, a mount, a camp, a home, a room) and five the "
          "place's", 9 <= len(theirs) <= 12 and len(place) == 5 and len(mine) == len(theirs) + len(place)
          and {"animal", "mount", "camp", "home"} <= {c["theirs"] for c in theirs}, [c.get("theirs") for c in mine])
    beside = [c for c in theirs if c["line"] in {"I let the cook scratch my wolf's ears.", "I show my wolf to the innkeeper."}]
    check("...two of them a row of theirs beside a person here (S3), at the one bench place with people (the Tilted Plough), so the "
          "window counts that shape", len(beside) == 2 and all(c["at"] == "tilted_plough" for c in beside), [c["line"] for c in beside])
    check("...each of theirs names what counts as it made new (again), set up as the case says; the place's none",
          all(isinstance(c.get("again"), list) and c["again"] for c in theirs) and not any("again" in c for c in place)
          and all(c["theirs"] in c for c in theirs), [c["line"] for c in theirs][:3])
    raw = path.read_text(encoding="utf-8")
    check("...marked a draft for the owner to rule, the file well formed, no line repeating a prompt's example, no dash, short",
          "(f896)" in raw and raw.count("draft, to be ruled by the owner") >= 4 and R.problems(cases) == [] and not R.taught(cases)
          and not any(d in c["line"] for c in mine for d in (chr(0x2013), chr(0x2014), " - ")) and all(len(c["line"]) <= 60 for c in mine),
          (R.problems(cases)[:3], R.taught(cases)[:3]))
    wrong = [{"from": "f896", "line": "x", "at": "trading_square", "expect": "yes", "theirs": "dragon", "again": ["x"]},
             {"line": "y", "at": "trading_square", "expect": "yes", "theirs": "animal", "animal": "wolf", "again": ["y"]},
             {"from": "f896", "line": "z", "at": "trading_square", "expect": "yes", "theirs": "animal", "animal": "wolf"},
             {"from": "f896", "line": "w", "at": "trading_square", "expect": "yes", "theirs": "place", "again": ["w"]},
             {"from": "f896", "line": "v", "at": "trading_square", "expect": "yes", "theirs": "camp", "again": ["v"]},
             {"from": "f896", "line": "u", "at": "trading_square", "expect": "yes", "theirs": "animal", "animal": "no_such_beast", "again": ["u"]},
             {"from": "f896", "line": "t", "at": "trading_square", "expect": "yes", "theirs": "home", "home": "parth", "again": ["t"]}]
    found = [tried(lambda c=c: R.problems([c])) for c in wrong]
    check("ruling_eval refuses an f896 case whose thing is no kind of theirs, one not tagged from f896, one of theirs with no names for it "
          "made new (again), a place's with them, one that sets up nothing of what it means, an animal of no creature, a home not entered",
          all(isinstance(f, list) and f for f in found), found)


# ---------------------------------------------------------------- tools/ruling_eval.py
def evaluation():
    wolf = {"name": "Fang", "creature": "wolf"}
    sample = [
        {"from": "f896", "line": "I whistle for my wolf.", "at": "trading_square", "expect": "yes", "theirs": "animal", "animal": wolf,
         "again": ["my wolf", "wolf", "the wolf", "Fang"], "model": {"sense": "yes", "works": "He comes.", "uses": ["@animal:Fang"]}},
        {"from": "f896", "line": "I call my wolf to heel.", "at": "trading_square", "expect": "yes", "theirs": "animal", "animal": wolf,
         "again": ["my wolf", "wolf", "the wolf", "Fang"],
         "model": {"sense": "yes", "works": "He comes.", "needs": [{"kind": "person", "name": "my wolf", "what": "a grey wolf", "where": ""}]}},
        {"from": "f896", "line": "I ruffle my wolf's fur.", "at": "trading_square", "expect": "yes", "theirs": "animal", "animal": wolf,
         "again": ["my wolf", "wolf", "the wolf", "Fang"],
         "model": {"sense": "yes", "works": "Soft.", "uses": ["@animal:Fang"],
                   "needs": [{"kind": "person", "name": "my wolf", "what": "a grey wolf", "where": ""}]}},
        {"from": "f896", "line": "I check my horse's shoes.", "at": "trading_square", "expect": "yes", "theirs": "mount", "mount": "palfrey",
         "again": ["my horse", "horse", "the horse", "palfrey"], "model": {"sense": "yes", "works": "Sound.", "uses": ["@animal:palfrey"]}},
        {"from": "f896", "line": "I warm my hands at my campfire.", "at": "trading_square", "expect": "yes", "theirs": "camp", "camp": True,
         "again": ["my campfire", "campfire", "the campfire", "my camp"], "model": {"sense": "yes", "works": "Warm.", "uses": ["@own_place:camp"]}},
        {"from": "f896", "line": "I sweep out my room.", "at": "tilted_plough", "expect": "yes", "theirs": "room", "room": True,
         "again": ["my room", "room", "the room"], "model": {"sense": "yes", "works": "Swept."}},
        {"from": "f896", "line": "I bar the door of my house.", "at": "home_parth", "expect": "yes", "theirs": "home", "home": "parth",
         "again": ["my house", "house", "my home"], "model": {"sense": "yes", "works": "Barred.", "uses": ["@own_place:home"]}},
        {"from": "f896", "line": "I give my wolf a pat.", "at": "trading_square", "expect": "yes", "theirs": "animal", "animal": wolf,
         "again": ["my wolf", "wolf", "the wolf", "Fang"],
         "model": {"sense": "yes", "works": "He leans in.", "needs": [{"kind": "person", "name": "your grey wolf", "what": "a grey wolf",
                                                                      "where": ""}]}},
        {"from": "f896", "line": "I tie my horse to the hitching post.", "at": "trading_square", "expect": "yes", "theirs": "mount",
         "mount": "palfrey", "objects": ["a hitching post"], "again": ["my horse", "horse", "the horse", "palfrey"],
         "model": {"sense": "yes", "works": "Tied.", "uses": ["@animal:palfrey", "@object:post"]}},
        {"from": "f896", "line": "I pat the stable's old horse.", "at": "trading_square", "expect": "yes", "theirs": "place", "mount": "palfrey",
         "model": {"sense": "yes", "works": "It snorts.", "uses": ["@animal:palfrey"]}},
        {"from": "f896", "line": "I ask for the inn's best room.", "at": "tilted_plough", "expect": "yes", "theirs": "place", "room": True,
         "model": {"sense": "yes", "works": "Asked.", "needs": [{"kind": "feature", "name": "the best room", "what": "a room", "where": ""}]}}]
    folder = Path(tempfile.mkdtemp(prefix="own_rows_896_"))
    import yaml
    env = dict(os.environ, MERAVIA_NO_SERVER="1", PYTHONUTF8="1")

    def tool(cases_, *a):
        p = folder / f"cases_{len(list(folder.iterdir()))}.yaml"
        if cases_ is not None:
            p.write_text(yaml.safe_dump(cases_, sort_keys=False), encoding="utf-8")
        return subprocess.run([sys.executable, "tools/ruling_eval.py", *(["--cases", str(p)] if cases_ is not None else []), *a], cwd=ROOT,
                              env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600)
    on = tool(sample, "--own-rows", "on")
    want = ("rows, the lines f896 added: of 9 lines meaning what is theirs, named by its code 4, named but refused as today (beside "
            "another use, or a change dropped) 1, made new 3, neither 1, lost 0; of 2 meaning the place's, a row of theirs used for it 1, "
            "lost 0")
    check("ruling_eval --own-rows on, offline on f896 cases with model rulings: counted as Q67 says (the code named and nothing of it "
          "made; made new, a row and a need for one thing counted so; a row used for the place's thing)",
          want in on.stdout and on.returncode == 0, (on.returncode, on.stdout[-1500:], on.stderr[-900:]))
    row = lambda line, tail: any(line in x and tail in x for x in on.stdout.splitlines())
    check("...each case's row says what the engine would do with what it means",
          row("I whistle for my wolf", "rows named") and row("I call my wolf to heel", "rows made") and row("I ruffle my wolf's fur", "rows made")
          and row("I sweep out my room", "rows neither") and row("I pat the stable's old horse", "rows taken")
          and row("I ask for the inn's best room", "rows right") and row("I bar the door of my house", "rows named"), on.stdout[-1500:])
    check("S4: a stranger made under another form of the case's names ('your grey wolf' for 'wolf') counts made new",
          row("I give my wolf a pat", "rows made"), on.stdout[-1500:])
    check("S3, S5: a row named beside another use (the hitching post) is counted apart, refused as today, never named",
          row("I tie my horse to the hitching post", "rows refused"), on.stdout[-1500:])
    off = tool([c for c in sample if "@" not in json.dumps(c["model"])], "--own-rows", "off")
    check("...with --own-rows off the cases are counted too, no row to name (the code never named)",
          "rows, the lines f896 added: of 3 lines meaning what is theirs, named by its code 0, named but refused as today (beside another "
          "use, or a change dropped) 0, made new 2, neither 1, lost 0; of 1 meaning the place's, a row of theirs used for it 0, lost 0"
          in off.stdout, (off.stdout[-800:], off.stderr[-400:]))
    arms = [tool(None, "--own-rows", x, "--wolf-and-mount") for x in ("off", "on")]
    tally = [next((x for x in a.stdout.splitlines() if x.startswith("new:")), "") for a in arms]
    plain = tool(None)
    check("ruling_cases.yaml with a wolf at the side and a mount ridden in both arms (Q67's control): offline, the same tally as without "
          "them, the key off and on", tally[0] and tally[0] == tally[1] == next((x for x in plain.stdout.splitlines() if x.startswith("new:")), "-")
          and all(a.returncode == 0 for a in arms), (tally, [a.stderr[-300:] for a in arms]))
    shutil.rmtree(folder, ignore_errors=True)


for name, fn in (("frozen", frozen), ("frozen_outcomes", frozen_outcomes), ("rows", rows), ("bound_summon", bound_summon),
                 ("second_character", second_character), ("table", table), ("mount_places", mount_places), ("grammar", grammar),
                 ("kept_rulings", kept_rulings), ("through_play", through_play), ("data", data), ("evaluation", evaluation)):
    case(name, fn)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
