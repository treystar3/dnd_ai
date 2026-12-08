"""(f888) Putting gear away has a kind, behind its own key (docs/design/77_engine_fault_fixes.md, fault 5; found by c248). "Put my sword
in my pack before I walk into the watch tower" lost the stow before the walk: the reader had no kind to name it and was never shown what
is worn or held, though the pane's unequip and the typed #unequip could do it. The game now knows a put_away kind always (the table, the
dispatch, failures.yaml, told.yaml, the ledger); only what the reader is told follows data/rules/interpret.yaml put_away_read: its kinds
block, its schema (llm/contracts.py told_kind, written per request) and a WORN AND HELD list of the acting character's gear by name.
Held here, the class away from the found line first:
- key off: every reader schema holds no put_away and differs from the key-on schema only by it; compound routing's is the same on and
  off; interpret_system returns today's named texts, the very objects; the request has no WORN AND HELD; validation accepts put_away;
- key on: both readers' texts gain the one put_away row right after equip's, built on the call and kept nowhere; the request lists the
  acting character's gear by name, one a line, in slot order, "(nothing)" when none;
- the handler, through the game's own turn: a held thing and a worn thing go to that character's pack with the pane's line and a
  put_away row; two in one line; two of one name, one each, by two lines and by the handler run twice (in one line the audit's repeat
  repair, engine/intent_audit.py fix, merges two steps that read the same: not changed here); then a move, in order; a name not
  listed refused with a told.yaml line and
  the move after it still done; a name differing only in case found; part of a name refused; a second character puts away their own,
  the first's untouched; a disguise piece through outfit_change as #unequip does; the clauses name the thing as listed, never a slot
  nor a pack thing of a like name;
- failures.yaml and told.yaml lines as the owner read them, their checks; the ledger's kind; data_check with the keys together, and a
  told_when naming no key refused;
- the nine corpus cases the owner ruled (Q19), read right offline with the key on, off and unset; a case's `worn` gone before the next;
  tools/interp_eval.py --put-away sets the key for a run.
Run: python tools/sim/put_away_888_test.py"""
import dataclasses
import json
import random
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 8)
simlib.install(stub)
shown = simlib.quiet_console()
import config
config.AUDIT_ENABLED = False                          # the reading is the plan the stub hands over: what the engine does with it is the point
from core.models import PublicPersona
from engine import actions, candidates, data_check, equipment, failures, items, ledger, public_identity, told
from llm.contracts import ActionIntent as A, ActionPlan, EncounterPlan, OtherWorldAction
from npc.models import NPC
from scenes import world_prompts as wp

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


KEY = "put_away_read"
SHIPPED = candidates.I.get(KEY, "absent")
DASHES = ("-", "\u2013", "\u2014")
ROW = ("they put away, sheathe, sling or take off gear listed under WORN AND HELD, into their own pack, one step for each thing; item = "
       "the thing's name exactly as WORN AND HELD lists it. Into the ITEM BOX is store.")
PUT_AWAY = "  put_away - " + ROW
EQUIP = "  equip - they equip, wield, wear, draw or put on gear from YOUR PACK"
check("the key ships off, in the data file", SHIPPED is False
      and "\nput_away_read: false" in Path("data/rules/interpret.yaml").read_text(encoding="utf-8"), SHIPPED)


class keyed:
    """interpret.yaml keys set for a block, and put back as they were (absent stays absent)."""
    def __init__(self, **keys):
        self.keys = keys

    def __enter__(self):
        self.was = {k: (k in candidates.I, candidates.I.get(k)) for k in self.keys}
        candidates.I.update(self.keys)

    def __exit__(self, *a):
        for k, (had, v) in self.was.items():
            if had:
                candidates.I[k] = v
            else:
                candidates.I.pop(k, None)


# ---- the table: the game knows put_away always; the reader is told it only with the key on
row = actions.BY_KIND.get("put_away")
kinds = [a.kind for a in actions.ACTIONS]
check("engine/actions.py has a put_away row right after equip's", row is not None and kinds.index("put_away") == kinds.index("equip") + 1
      if row is not None else False, kinds)
if row is not None:
    check("...filling item, with no verbs and no words, needed by nothing after it, no time of its own, told only with put_away_read, its "
          "item no pack thing", row.fills == ("item",) and row.verbs == () and row.words == () and row.needed_by_rest is False
          and row.minutes is None and not row.targeted and row.unread == () and getattr(row, "told_when", None) == KEY
          and getattr(row, "item_in_pack", None) is False, row)
    check("...its words to the reader, as approved", " ".join(row.prompt.split()) == ROW, row.prompt)
check("...so KINDS and BY_KIND hold it; the audit's verbs, the action words, the targeted kinds and the time costs do not",
      "put_away" in actions.KINDS and not any("put_away" in v for v in actions.VERB_KINDS.values())
      and all(w in {w for a in actions.ACTIONS if a.kind != "put_away" for w in a.verbs + a.words} for w in actions.ACTION_WORDS)
      and "put_away" not in actions.TARGETED and "put_away" not in actions.TIME_COST)
LESS = tuple(a for a in actions.ACTIONS if a.kind != "put_away")
ON = frozenset({KEY})
t_off, t_on = tried(actions.table, False), tried(actions.table, False, ON)
check("table(False): ACTIONS less put_away, in order; table(False, on): every row of ACTIONS", t_off == LESS and t_on == actions.ACTIONS,
      (t_off if isinstance(t_off, str) else len(t_off), t_on if isinstance(t_on, str) else len(t_on)))
t_both = tried(actions.table, True, ON)
check("...with forage's seek too, both rows keyed in, every other row the same object", isinstance(t_both, tuple)
      and [a.kind for a in t_both] == kinds and next(a for a in t_both if a.kind == "forage") is actions.FORAGE_SEEK
      and all(a is b for a, b in zip(t_both, actions.ACTIONS) if a.kind != "forage"), t_both if isinstance(t_both, str) else "")
keys_on, is_told = getattr(actions, "keys_on", None), getattr(actions, "is_told", None)
with keyed(put_away_read=False):
    off_state = (tried(keys_on) if keys_on else "no keys_on", tried(is_told, "put_away") if is_told else "no is_told",
                 tried(actions.told, "put_away"))
with keyed(put_away_read=True):
    on_state = (tried(keys_on) if keys_on else "no keys_on", tried(is_told, "put_away") if is_told else "no is_told",
                tried(actions.told, "put_away"))
check("keys_on and is_told follow the key: off, none on and put_away not told, its row still the kind's (told falls back to BY_KIND)",
      off_state[0] == frozenset() and off_state[1] is False and off_state[2] is row, off_state)
check("...on, put_away_read on and put_away told", on_state[0] == ON and on_state[1] is True and on_state[2] is row, on_state)
check("...a kind with no key is told always", is_told is not None and tried(is_told, "move") is True)
check("prompt_block(): every keyed kind off, today's block (table(False))", actions.prompt_block() == tried(actions.prompt_block, (), LESS))


# ---- key off: every reader schema holds no put_away, and differs from the key-on one only by it
def schemas() -> dict:
    """Every reader schema, written now (AgreementPlan's through schema_for, which writes it at the call)."""
    from llm import action_reading as ar, observation_reading as obr
    from scenes import agreement_reader as agr, compound_routing as cr, investigation, road_reading
    from engine import interpreter_context as ic
    src = {"o1": NS(contact="npc1")}
    shapes = {"ActionPlan": ActionPlan, "EncounterPlan": EncounterPlan, "ObservedActionPlan": obr.ObservedActionPlan,
              "ObservedEncounterPlan": obr.ObservedEncounterPlan, "ObservedCampIntent": obr.ObservedCampIntent,
              "AgreementPlan": agr.schema_for(agr.ReadingScene("traveler", "yard", 1, "", (), (), ())),
              "ContractReading": ar.ContractReading, "compound routing": cr.contract_for(()),
              "compound routing to two": cr.contract_for(("h1", "h2")),
              "investigation": investigation.contract(ActionPlan, src), "road_reading": road_reading.contract(ActionPlan),
              "road_reading (encounter)": road_reading.contract(EncounterPlan),
              "interpreter_context": ic.independent_contract(ActionPlan),
              "interpreter_context (observed encounter)": ic.independent_contract(obr.ObservedEncounterPlan)}
    return {k: v.model_json_schema() for k, v in shapes.items()}


def stripped(x):
    """The schema with put_away taken out of every enum."""
    if isinstance(x, dict):
        return {k: ([e for e in v if e != "put_away"] if k == "enum" and isinstance(v, list) else stripped(v)) for k, v in x.items()}
    return [stripped(e) for e in x] if isinstance(x, list) else x


has = lambda s: "put_away" in json.dumps(s)
with keyed(put_away_read=False):
    off = schemas()
with keyed(put_away_read=True):
    on = schemas()
with keyed(put_away_read=False):
    again = schemas()
OFFERS = [k for k in off if not k.startswith(("compound", "ObservedCampIntent"))]      # the schemas that carry the action kinds
check("key off: no reader schema holds put_away", not [k for k in off if has(off[k])], [k for k in off if has(off[k])])
check("key on: each reader schema that carries the action kinds offers put_away", all(has(on[k]) for k in OFFERS),
      [k for k in OFFERS if not has(on[k])])
check("...and with put_away taken out of its enums, each is the key-off schema: the one difference is put_away",
      all(stripped(on[k]) == off[k] for k in off), [k for k in off if stripped(on[k]) != off[k]])
check("compound routing's schema is the same with the key on, and never offers put_away",
      all(on[k] == off[k] and not has(on[k]) for k in off if k.startswith("compound")))
check("off again: today's again (the schema follows the key each time it is written)", again == off)
with keyed(put_away_read=False):
    took = (tried(lambda: A(kind="put_away", item="copper longsword").kind),
            tried(lambda: OtherWorldAction(kind="put_away", summary="x", subject="wider_world").kind),
            tried(lambda: ActionPlan.model_validate({"actions": [{"kind": "put_away", "item": "x"}]}).actions[0].kind))
check("validation accepts put_away with the key off (only a test's stub can send one)", took == ("put_away",) * 3, took)


# ---- the reader's text: today's named objects with every keyed kind off, the one row added with put_away_read on
def changed(a: str, b: str) -> tuple:
    o, n = a.splitlines(), b.splitlines()
    return [l for l in o if l not in n], [l for l in n if l not in o]


for (enc, fs), attr in {(False, False): "INTERPRET_SYSTEM", (True, False): "ENCOUNTER_SYSTEM", (False, True): "INTERPRET_SYSTEM_SEEK",
                        (True, True): "ENCOUNTER_SYSTEM_SEEK"}.items():
    named = getattr(wp, attr)
    t0 = tried(wp.interpret_system, encounter=enc, forage_seek=fs, on=frozenset())
    with keyed(put_away_read=False):
        t_unset = wp.interpret_system(encounter=enc, forage_seek=fs)
    check(f"{attr}: every keyed kind off, interpret_system returns today's text, the very object (on given and unset)",
          t0 is named and t_unset is named, t0[:80] if isinstance(t0, str) else t0)
    t1 = tried(wp.interpret_system, encounter=enc, forage_seek=fs, on=ON)
    gone, added = changed(named, t1)
    lines_ = t1.splitlines()
    check(f"{attr}: put_away_read on, the one line added is the put_away row, right after equip's; every other line today's",
          gone == [] and added == [PUT_AWAY] and lines_.index(PUT_AWAY) - 1 == next(i for i, l in enumerate(lines_) if l.startswith(EQUIP))
          and len(lines_) == len(named.splitlines()) + 1, (gone, added))
    check(f"{attr}: ...in ASCII, with no dash past the block's own separator", all(l.isascii() for l in added)
          and not any(d in l.removeprefix("  put_away - ") for l in added for d in DASHES), added)
    with keyed(put_away_read=True):
        t_key = wp.interpret_system(encounter=enc, forage_seek=fs)
    check(f"{attr}: ...chosen by the key at request time, and built on the call: the same words each time, kept in no name of the module",
          t_key == t1 and not any(isinstance(v, str) and PUT_AWAY in v for v in vars(wp).values()), t_key == t1)

# ---- the request: WORN AND HELD with the key on only
ARGS = ("Day 1 10:00", "Riverhaven", [], [], [], None, None, "sheathe my longsword")
plain = wp.interpret_request(*ARGS, pack=["rope"])
listed = tried(wp.interpret_request, *ARGS, pack=["rope"], worn=["copper longsword", "copper helm"])
empty = tried(wp.interpret_request, *ARGS, pack=["rope"], worn=[])
check("interpret_request: no worn, no WORN AND HELD; worn given, after YOUR PACK the heading and one name a line",
      "WORN AND HELD" not in plain and listed == plain.replace("YOUR PACK: rope\n", "YOUR PACK: rope\nWORN AND HELD:\n  copper longsword\n"
                                                                "  copper helm\n"), listed)
check("...and '  (nothing)' when nothing is worn or held", empty == plain.replace("YOUR PACK: rope\n", "YOUR PACK: rope\nWORN AND HELD:\n  (nothing)\n"), empty)

# ---- the game's own turn
REQ = []
real_plan = stub.a_ActionPlan


def a_plan(u, k):
    if "repeat_clause" not in k["format"].get("properties", {}):                  # the reading, not the current-input check (c160)
        REQ.append((k["format"].get("title"), next((m["content"] for m in k["messages"] if m["role"] == "system"), ""), u))
    return real_plan(u, k)
stub.a_ActionPlan = a_plan
g = simlib.campaign("put_away_888", seed=8, location="riverhaven")
ws, store = g.scene, g.store
ws.enter("riverhaven")
ws.wildlife = None
ws.maybe_encounter = lambda *a, **k: False                 # no meeting on the way: what the line does is the point
ORDER = []
real_put, real_move = getattr(ws, "on_put_away", None), ws.on_move
if real_put is not None:
    ws.on_put_away = lambda intent, text: (ORDER.append(("put_away", ws.acting, intent.item)), real_put(intent, text))[1]
ws.on_move = lambda intent, text: (ORDER.append(("move", ws.acting, intent.destination)), real_move(intent, text))[1]
me = lambda: ws.player_of(ws.acting).character
make = lambda base: items.make(base, "common", 5)
name = items.display_name
NOT_HELD = ["You aren't holding or wearing that.", "That isn't in your hands or on you.", "You're not holding that."]   # (f890) after the blind reads


def request(text: str, on) -> tuple:
    stub.plan = [{"kind": "look"}]
    REQ.clear()
    with keyed(put_away_read=on):
        ws.interpret(text)
    return REQ[0] if REQ else ("", "", "")


def play(text: str, plan: list, on=True) -> list:
    """One line through the turn, the reader stubbed with `plan`, the key as given: the notes the player read."""
    stub.plan = [dict(s) for s in plan]
    ORDER.clear()
    n0 = len(shown)
    with keyed(put_away_read=on):
        ws.last_text = text
        ws.turn(text)
    return [t for k, t in shown[n0:] if k == "note"]


def held(c=None) -> dict:
    return {s: name(i) for s, i in (c or me()).equipment.items()}


def packed(c=None) -> list:
    return [name(i) for i in (c or me()).inventory]


sword, helm, mace = make("longsword"), make("iron_helm"), make("mace")
c = me()
c.inventory = [mace]                                                      # a pack thing a pack lookup of "copper longsword" would find
c.equipment = {"head": helm, "main_hand": sword}                          # held and worn, the dict not in slot order
store.save_player(ws.player)
off_r, on_r = request("sheathe my longsword", False), request("sheathe my longsword", True)
WORN = "WORN AND HELD:\n  copper longsword\n  copper helm\n"
check("key off: the request has no WORN AND HELD and the reader's text is today's", off_r[0] == "ActionPlan" and "WORN AND HELD" not in off_r[2]
      and off_r[1].startswith(wp.INTERPRET_SYSTEM), (off_r[0], off_r[2][:200]))
check("key on: the request lists the acting character's gear by name, one a line, in slot order (hand before head); nothing else differs",
      WORN in on_r[2] and on_r[2].replace(WORN, "", 1) == off_r[2], on_r[2][on_r[2].find("YOUR PACK"):][:160])
sys_on = tried(wp.interpret_system, on=ON)
check("...and the reader's text is the key-on one", on_r[1] == off_r[1].replace(wp.INTERPRET_SYSTEM, sys_on, 1) and PUT_AWAY in on_r[1])
check("equipment.worn: (slot, item) in equipment.yaml's slot order", [s for s, _ in tried(equipment.worn, c) or []] == ["main_hand", "head"]
      if hasattr(equipment, "worn") else False)
c.equipment = {}
nothing = request("take off my helm", True)
check("...'(nothing)' when nothing is worn or held", "WORN AND HELD:\n  (nothing)\n" in nothing[2], nothing[2][nothing[2].find("YOUR PACK"):][:120])

# a held thing, then a worn one
c.equipment = {"main_hand": sword, "head": helm}
seen = play("sheathe my longsword", [{"kind": "put_away", "item": "copper longsword", "summary": "sheathe the longsword"}])
rows = [r for r in ledger.last() if r.get("kind") == "put_away"]
check("key on, a held thing: 'sheathe my longsword' puts the copper longsword in the pack, the helm still worn",
      held() == {"head": "copper helm"} and sword.uid in [i.uid for i in me().inventory], (held(), packed()))
check("...the player reads the pane's own line", "You put away the copper longsword." in seen, seen)
check("...and the turn's record has the put_away row: what, the item, whose, and the narrator's say", len(rows) == 1
      and rows[0].get("facts") == {"what": "copper longsword"} and rows[0].get("item") == sword.uid and rows[0].get("of") == ws.acting
      and rows[0].get("say") == "The player puts away their copper longsword; it is in their pack now.", rows)
seen = play("take off my helm and put it in my pack", [{"kind": "put_away", "item": "copper helm"}])
check("a worn thing: the helm comes off into the pack", held() == {} and helm.uid in [i.uid for i in me().inventory]
      and "You put away the copper helm." in seen, (held(), seen))

# two in one line; two of one name; case aside; part of a name
c = me()
c.inventory, c.equipment = [mace], {"main_hand": sword, "head": helm}
seen = play("put away my sword and take off my helm", [{"kind": "put_away", "item": "copper longsword"}, {"kind": "put_away", "item": "copper helm"}])
check("two in one line: both go, in order", held() == {} and {sword.uid, helm.uid} <= {i.uid for i in me().inventory}
      and [o[2] for o in ORDER] == ["copper longsword", "copper helm"], (held(), ORDER))
d1, d2 = make("dagger"), make("dagger")
c.inventory, c.equipment = [], {"off_hand": d2, "main_hand": d1}
play("put my dagger away", [{"kind": "put_away", "item": "copper dagger"}])
check("two of one name: the first still held, in slot order, goes (main hand first)", held() == {"off_hand": "copper dagger"}
      and [i.uid for i in me().inventory] == [d1.uid], (held(), packed()))
play("and the other one", [{"kind": "put_away", "item": "copper dagger"}])
check("...and a second step, the next line, takes the second: one each", held() == {}
      and sorted(i.uid for i in me().inventory) == sorted([d1.uid, d2.uid]), (held(), packed()))
# (f888) in one line the audit's repeat repair (engine/intent_audit.py fix) merges two steps that read the same: the handler is held here
c.equipment, c.inventory = {"off_hand": d2, "main_hand": d1}, []
for _ in range(2):
    tried(lambda: ws.on_put_away(A(kind="put_away", item="copper dagger"), "put both daggers away")) if real_put else None
check("...two steps of one name, the handler run for each: both go, one each", held() == {}
      and sorted(i.uid for i in me().inventory) == sorted([d1.uid, d2.uid]), (held(), packed()))
c.equipment, c.inventory = {"off_hand": d2, "main_hand": d1}, []
play("put both daggers away", [{"kind": "put_away", "item": "copper dagger"}, {"kind": "put_away", "item": "copper dagger"}])
check("KNOWN (doc 77, found while building; a follow-up): in one line the repeat repair merges the second step of one name, "
      "so one dagger goes and the other stays in hand", held() == {"off_hand": "copper dagger"}
      and [i.uid for i in me().inventory] == [d1.uid], (held(), packed()))
c.inventory, c.equipment = [], {"main_hand": sword}
play("sheathe my sword", [{"kind": "put_away", "item": "COPPER Longsword"}])
check("a name differing only in case is found", held() == {} and [i.uid for i in me().inventory] == [sword.uid], (held(), packed()))
c.inventory, c.equipment = [], {"main_hand": sword}
seen = play("sheathe my longsword", [{"kind": "put_away", "item": "longsword"}])
check("part of a name ('longsword' for 'copper longsword') is refused with a told.yaml line; the sword stays in hand",
      held() == {"main_hand": "copper longsword"} and me().inventory == [] and any(s in NOT_HELD for s in seen), (held(), seen))

# the clauses name the thing as listed: never a slot, never a pack thing of a like name
c.inventory, c.equipment = [mace], {"main_hand": sword}
aim = tried(lambda: ws.aim_of(A(kind="put_away", item="copper longsword")))
done = tried(lambda: ws.done_of(A(kind="put_away", item="copper longsword")))
check("the aim and done clauses name the thing as WORN AND HELD lists it ('put away your copper longsword'), not the copper mace "
      "in the pack, never a slot", aim == "put away your copper longsword" and done == "put away your copper longsword"
      and not any(w in aim + done for w in ("main", "hand", "mace", "slot")), (aim, done))
check("...with no thing named, 'put your gear away'", tried(lambda: ws.aim_of(A(kind="put_away"))) == "put your gear away"
      and tried(lambda: ws.done_of(A(kind="put_away"))) == "put your gear away")
check("...and a kind whose item is a pack thing still has it looked up in the pack (equip)", ws.thing_named(A(kind="equip", item="copper")) == "copper mace")

# a disguise piece, through outfit_change as #unequip
hood = make("warded_hood")
c.inventory, c.equipment = [], {"head": hood}
state = ws.player_of(ws.acting)
state.public_persona = PublicPersona(name="Grey Heron", disguise=hood.base)
ada = NPC(id="ada", name="Ada", role="guard", people="human", location=state.location)
store.save_npc(ada)
ws.present = [ada]
changes = []
real_change = ws.outfit_change
ws.outfit_change = lambda who: (changes.append(who), real_change(who))[1]
was_alias = public_identity.visible_ref(state, ws.acting) == public_identity.alias_ref(ws.acting)
tried(ws.on_put_away, A(kind="put_away", item=name(hood)), "take off my hood") if real_put else None
del ws.outfit_change
check("a disguise piece put away goes through outfit_change for the acting character, as #unequip does: the face is the character's "
      "own again and the one who saw it links the two", was_alias and changes == [ws.acting]
      and public_identity.visible_ref(state, ws.acting) == ws.acting and public_identity.linked(store.load_npc("ada"), ws.acting)
      and hood.uid in [i.uid for i in me().inventory], (was_alias, changes, held()))
state.public_persona = None
ws.present = []

# then a move, in order; a refused one does not stop the move after it
c.inventory, c.equipment = [], {"main_hand": d1}
play("sheathe my dagger, then walk to the river temple", [{"kind": "put_away", "item": "copper dagger"},
                                                          {"kind": "move", "destination": "riverhaven_temple"}])
check("put_away then a move: in order, the dagger packed, then the walk", [o[0] for o in ORDER] == ["put_away", "move"] and held() == {}
      and ws.player_of(ws.acting).location == "riverhaven_temple", (ORDER, held(), ws.player_of(ws.acting).location))
ws.player_of(ws.acting).location = "riverhaven"
ws.enter("riverhaven")
c.inventory, c.equipment = [], {"main_hand": d1}
seen = play("take off my gloves and walk to the river temple", [{"kind": "put_away", "item": "gloves"},
                                                                {"kind": "move", "destination": "riverhaven_temple"}])
refused = [r for r in ledger.last() if r.get("kind") == "refused"]
check("a name not listed ('gloves') is refused with one of told.yaml's lines, the refusal recorded as put_away's",
      any(s in NOT_HELD for s in seen) and [r.get("step") for r in refused] == ["put_away"] and held() == {"main_hand": "copper dagger"},
      (seen, refused))
check("...and the move after it still happens (needed by nothing after it)", [o[0] for o in ORDER] == ["put_away", "move"]
      and ws.player_of(ws.acting).location == "riverhaven_temple", (ORDER, ws.player_of(ws.acting).location))

# a second character puts away their own; the first's untouched
ws.player_of(ws.acting).location = "riverhaven"
ws.enter("riverhaven")
first = ws.player
first.character.inventory, first.character.equipment = [], {"main_hand": sword}
store.save_player(first)
second = simlib.stood_beside(ws, "second")
second.character.inventory, second.character.equipment = [], {"main_hand": mace}
both = ws.player_of
ws.player_of = lambda who: first if who == first.character.id else both(who)      # both records the scene's, by id
before = first.model_dump()
ws.player = second                                                                  # the second character's line
asked2 = request("put my mace away", True)
play("put my mace away", [{"kind": "put_away", "item": "copper mace"}])
check("a second character: the request's WORN AND HELD is theirs (the mace), not the first's sword",
      "WORN AND HELD:\n  copper mace\n" in asked2[2] and "copper longsword" not in asked2[2][asked2[2].find("WORN AND HELD"):][:60], asked2[2][-400:])
check("...their mace goes to their own pack, by their id", ORDER[:1] == [("put_away", "second", "copper mace")]
      and second.character.equipment == {} and [i.uid for i in second.character.inventory] == [mace.uid], (ORDER, held(second.character)))
ws.player = first
del ws.player_of
check("...and the first character's record is untouched", first.model_dump() == before and held(first.character) == {"main_hand": "copper longsword"})

# ---- failures.yaml, told.yaml and the ledger
F = failures.F
STOOD = ["You put away your {what}.", "You stow your {what} in the pack.", "You put your {what} in your pack.", "You tuck your {what} away.",
         "You put your {what} back in your pack.", "You put your {what} away."]   # (f890) after the blind reads
check("failures.yaml done.put_away and missed.put_away: the two clauses as approved",
      (F.get("done") or {}).get("put_away") == ["put away your {what}", "put your gear away"]
      and (F.get("missed") or {}).get("put_away") == ["put away your {what}", "put your gear away"])
check("failures.yaml stood.put_away: the six lines as approved", (F.get("stood") or {}).get("put_away") == STOOD, (F.get("stood") or {}).get("put_away"))
check("...failures.py's clause and stood checks pass", failures.clause_problems() == [] and failures.problems() == [],
      (failures.clause_problems() + failures.problems())[:3])
line = failures.stood_lines([{"kind": "put_away", "facts": {"what": "copper longsword"}}])
check("...a put_away row whose passage could not be written is told by its own stood line", len(line) == 1
      and line[0] in [s.format(what="copper longsword") for s in STOOD], line)
check("told.yaml put_away_not_held: the three refusals as approved, and told.py's check passes", told.T.get("put_away_not_held") == NOT_HELD
      and told.problems() == [], (told.T.get("put_away_not_held"), told.problems()))
check("every new line ASCII with no dash", all(l.isascii() and not any(d in l for d in DASHES) for l in STOOD + NOT_HELD + [ROW]))
ledger.begin()
added = tried(ledger.add, "put_away", {"what": "copper longsword"}, item="x", of=ws.acting, say="s")
check("ledger.add('put_away') is accepted: a declared kind", isinstance(added, dict) and "put_away" in ledger.KINDS, added)
ledger.begin()

# ---- the keys together, through the startup check
found = data_check.check()
check("the startup check finds nothing as shipped", found == [], found[:3])
for fs in (False, True):
    for pa in (False, True):
        with keyed(forage_seek_told=fs, put_away_read=pa):
            found = data_check.check()
        check(f"...nor with forage_seek_told {fs} and put_away_read {pa}", found == [], found[:3])
with keyed(forage_seek_told=True, put_away_read=True, ways_out_shown=True, exit_shortcut_aside=True):
    found = data_check.check()
check("...nor with every key of the reader on (ways_out_shown and exit_shortcut_aside too)", found == [], found[:3])
with keyed(put_away_read="yes"):
    found = data_check.check()
check("...it refuses put_away_read that is not true or false", any(KEY in p for p in found), found[:3])
kept = actions.ACTIONS
try:
    actions.ACTIONS = tuple(dataclasses.replace(a, told_when="no_such_key_888") if a.kind == "put_away" else a for a in kept)
    found = data_check.check()
except TypeError as e:                                # before f888: no told_when
    found = [str(e)]
finally:
    actions.ACTIONS = kept
check("...and a told_when naming no key of interpret.yaml", any("no_such_key_888" in p for p in found), found[:3])
real_enc = wp.ENCOUNTER_SYSTEM
try:                                                  # the block the keyed row is put into no longer matches: the row never gets in
    wp.ENCOUNTER_SYSTEM = "\n".join(l for l in real_enc.splitlines() if not l.startswith("  equip - "))
    found = data_check.check()
finally:
    wp.ENCOUNTER_SYSTEM = real_enc
check("...and an encounter reader's text that, with put_away_read on, does not describe put_away",
      any("encounter reader" in p and "put_away" in p for p in found), found[:3])

# ---- the corpus: the nine cases the owner ruled (Q19), and --put-away
from tools import interp_eval
NINE = {
    "sheathing_the_longsword_puts_it_away": ("riverhaven", ["longsword"], "sheathe my longsword",
                                             [{"kind": "put_away", "item": "copper longsword"}],
                                             {"handled_by": "interpret", "kinds": ["put_away"], "first": {"item": "copper longsword"}}),
    "taking_off_the_helm_into_the_pack_puts_it_away": ("riverhaven", ["longsword", "iron_helm"], "take off my helm and put it in my pack",
                                                       [{"kind": "put_away", "item": "copper helm"}],
                                                       {"handled_by": "interpret", "kinds": ["put_away"], "first": {"item": "copper helm"}}),
    "putting_away_the_sword_and_taking_off_the_helm_is_two_steps": (
        "redstone", ["longsword", "iron_helm"], "put away my sword and take off my helm",
        [{"kind": "put_away", "item": "copper longsword"}, {"kind": "put_away", "item": "copper helm"}],
        {"handled_by": "interpret", "kinds": ["put_away", "put_away"], "steps": [{"item": "copper longsword"}, {"item": "copper helm"}]}),
    "slinging_the_buckler_on_the_back_puts_it_away": ("redstone", ["mace", "buckler"], "sling my buckler on my back",
                                                      [{"kind": "put_away", "item": "copper buckler"}],
                                                      {"handled_by": "interpret", "kinds": ["put_away"], "first": {"item": "copper buckler"}}),
    "sheathing_the_dagger_then_the_river_temple_runs_in_order": (
        "riverhaven", ["dagger"], "sheathe my dagger, then walk to the river temple",
        [{"kind": "put_away", "item": "copper dagger"}, {"kind": "move", "destination": "riverhaven_temple"}],
        {"handled_by": "interpret", "kinds": ["put_away", "move"], "first": {"item": "copper dagger"}, "moves": ["riverhaven_temple"]}),
    "putting_my_sword_away_with_a_mace_in_hand_is_the_mace": ("redstone", ["mace"], "put my sword away",
                                                              [{"kind": "put_away", "item": "copper mace"}],
                                                              {"handled_by": "interpret", "kinds": ["put_away"], "first": {"item": "copper mace"}}),
    "taking_off_gloves_not_worn_names_the_gloves": ("redstone", ["mace"], "take off my gloves", [{"kind": "put_away", "item": "gloves"}],
                                                    {"handled_by": "interpret", "kinds": ["put_away"], "first": {"item": "gloves"}}),
    "tipping_my_hat_is_a_gesture_not_put_away": ("riverhaven", ["longsword", "iron_helm"], "I tip my hat to the dockhands",
                                                 [{"kind": "other", "summary": "tip my hat to the dockhands"}],
                                                 {"handled_by": "interpret", "kinds": ["other"]}),
    "putting_the_sword_in_the_pack_before_the_watch_tower_runs_in_order": (
        "trading_square", None, "Put my sword in my pack before I walk into the watch tower.",
        [{"kind": "put_away", "item": "copper longsword"}, {"kind": "move", "destination": "watch_tower"}],
        {"handled_by": "interpret", "kinds": ["put_away", "move"], "first": {"item": "copper longsword"}, "moves": ["watch_tower"]}),
}
cases = interp_eval.load_cases()
by = {c_["name"]: c_ for c_ in cases}
wrong = [n for n, (p, w, t, plan, exp) in NINE.items() if n not in by or by[n]["scene"].get("place") != p or by[n]["scene"].get("worn") != w
         or by[n]["text"] != t or by[n].get("plan") != plan or by[n].get("expect") != exp]
check("the nine are in the corpus, in the doc's order and last: each line, its place and gear, the owner's reading as its plan",
      not wrong and [c_["name"] for c_ in cases[-9:]] == list(NINE), wrong or [c_["name"] for c_ in cases[-9:]])
check("the corpus has no problem", interp_eval.problems(cases) == [], interp_eval.problems(cases)[:3])
own, _ = simlib.make_character("warrior", random.Random(1))                    # the bench character, as the bench makes it
OWN = sorted(name(i) for i in own.equipment.values())
SEEN = []
real_run = interp_eval.Bench.run


def run(self, case, plan=None):
    out = real_run(self, case, plan)
    SEEN.append((case["name"], candidates.I.get(KEY), sorted(name(i) for i in self.ws.player.character.equipment.values())))
    return out
interp_eval.Bench.run = run
outs = {}
try:
    for st in (True, False, None):
        SEEN.clear()
        try:
            outs[st] = (interp_eval.evaluate([by[n] for n in NINE if n in by], quiet=True, save="put_away_888_bench", put_away=st), list(SEEN))
        except TypeError as e:                         # before f888: no such argument
            outs[st] = ({"wrong": [str(e)], "cases": 0}, [])
finally:
    interp_eval.Bench.run = real_run
for st, label in ((True, "on"), (False, "off"), (None, "unset")):
    check(f"--put-away {label}: the nine read right offline", outs[st][0]["wrong"] == [] and outs[st][0]["cases"] == 9, outs[st][0].get("wrong"))
check("...the key on for every case of the run with on, off with off, as data has it unset; and as data has it after",
      [s[1] for s in outs[True][1]] == [True] * 9 and [s[1] for s in outs[False][1]] == [False] * 9
      and [s[1] for s in outs[None][1]] == [SHIPPED] * 9 and candidates.I.get(KEY) is SHIPPED, [s[1] for s in outs[True][1]])
want = [sorted(name(make(b)) for b in w) if w is not None else OWN for (_, w, _, _, _) in NINE.values()]
check("each case wears what its `worn` lists; the last, with none, the bench character's own (the eighth's helm gone before it)",
      [s[2] for s in outs[True][1]] == want and want[-1] == ["copper longsword"], [s[2] for s in outs[True][1]])
ran = subprocess.run([sys.executable, "tools/interp_eval.py", "--put-away", "on", "--only", ",".join(NINE)], capture_output=True, text=True,
                     encoding="utf-8")
check("the tool takes --put-away on, says so, and reads the nine right", ran.returncode == 0 and "9/9 right" in ran.stdout
      and "put away told to the reader: on" in ran.stdout, (ran.returncode, ran.stdout[-400:], ran.stderr[-400:]))
doc = interp_eval.__doc__ or ""
check("the tool's docstring names the scene field worn and the flag --put-away", "worn [" in doc and "--put-away" in doc)

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
