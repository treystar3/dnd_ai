"""(f1058) The first-time notes, four corrections. The game's note is the last thing of an input: what a person present says of what
has just happened is said first, then the notes in the order they came due, for a typed line, a pane's command and a fight's round
alike; each is marked as shown in the operation that noted it and stays in its unshown page until it is printed, and an input rolled
back leaves it owed. item_free and item_handed are due only at or under the row's share of health; resting the first time a character
is under the row's share of health where a wait brings nothing on them; order_free not while a fight waits for a word of theirs.
Held with notes of the test's own, a speaker and a hire of the test's own, and a second character.
Run: python tools/sim/notes_1058_test.py"""
import sys
from dataclasses import dataclass, field
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 1058)
simlib.install(stub)
SHOWN = simlib.quiet_console(("narrate", "say", "npc_says", "dialogue", "note", "ledger"))
from ui import console                                                                               # noqa: E402
console.put("status_block", lambda *a, **k: None)
console.put("combat_state", lambda *a, **k: False)
console.put("combat_panel", lambda *a, **k: None)
from engine import actor, combat, data_check, domain_events as de, inventory, notes, pools          # noqa: E402
from llm.gateway import LLMError                                                                     # noqa: E402
from npc import unasked                                                                              # noqa: E402
from npc.models import NPC                                                                           # noqa: E402
from scenes import combat_scene as cs                                                                # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


@dataclass(frozen=True)
class Chimed(de.Deed):
    """A deed of the test's own, which no reaction takes."""
    kind: str = field(init=False, default="chimed_1058")


ROWS = dict(notes.NOTES)
T_DEED, T_LATER, T_ROUND = "A note of the test's own, on a deed.", "A later note of the test's own.", "A note of the test's own, at a round's end."
SAID = "Saw the whole thing, I did."


def only(**rows):
    notes.NOTES.clear()
    notes.NOTES.update(rows)


def own(hang, text):
    return {"hangs": hang, "reads": "always", "text": text}


W = {}
g = simlib.campaign("notes_1058", cls="warrior", seed=1058, location="parth")
W["ws"] = ws = g.scene
ws.enter("parth")
ME = ws.acting
pip = NPC(id="pip1058", name="Pip Ashdown", people="human", role="miller", location="parth", tier="known")
ws.store.save_npc(pip)
MOMENT = unasked.Moment("m1058", "Something has just chimed.", tells=(unasked.Tell("they heard it", (), SAID),))
UNSHOWN = []                                                  # what the unshown pages hold while the remark is asked


def voice(u, k):
    UNSHOWN.append([x for e in ws.store.unshown().values() for x in e.get("lines", [])])
    return {"passage": f'"{SAID}"'}


stub.a_NPCVoice = voice


def page(n0):
    return [t for _k, t in SHOWN[n0:]]


def where(got, text):
    return next((i for i, t in enumerate(got) if text in str(t)), None)


def row():
    return ws.store.load_notes_shown()


def remarked():
    ws.remark_due(pip.id, MOMENT, of=ws.acting)


real_look = type(ws).on_look
real_say = ws.say_remarks


def say_with_pip(text):
    """The speaker is there when the remarks are said, whoever the hour has sent home."""
    if not any(n.id == pip.id for n in ws.present):
        ws.present.append(pip)
    real_say(text)


ws.say_remarks = say_with_pip
FAIL = [False]


def chiming(by="", remark=True):
    def look(intent, text):
        real_look(ws, intent, text)
        if remark:
            remarked()
        ws.notice(Chimed(minute=ws.minutes, place=ws.player.location, by=by))
        if FAIL[0]:
            raise LLMError("the model failed")
    ws.on_look = look


def play(text, plan=None):
    stub.plan = plan or [{"kind": "look"}]
    n0 = len(SHOWN)
    ws.play(text)
    return page(n0)


# ---- 1. a typed line: the remark first, then the notes in the order they came due
only(t_deed=own("Chimed", T_DEED), t_later=own("turn_end", T_LATER))
chiming()
FAIL[0] = True
got = play("I look around.")
check("a line rolled back shows no note and leaves it owed", where(got, T_DEED) is None and not row().get(ME), (got, row()))
FAIL[0] = False
UNSHOWN.clear()
got = play("I look about me.")
said, a, b = where(got, SAID), where(got, T_DEED), where(got, T_LATER)
check("a typed line: the remark, then the deed's note, then the turn's end's, last on the page",
      None not in (said, a, b) and said < a < b and b == len(got) - 1, got)
check("...each marked as shown", row().get(ME) == ["t_deed", "t_later"], row())
check("...held in its unshown page until it is printed", UNSHOWN and T_DEED in UNSHOWN[0] and T_LATER in UNSHOWN[0], UNSHOWN)
check("...and nothing is left unshown after", not ws.store.unshown(), ws.store.unshown())
got = play("I look around again.")
check("...shown once", where(got, T_DEED) is None and where(got, T_LATER) is None, got)

# ---- a second character: their note waits for the remark too
second = simlib.stood_beside(ws, "second")
chiming(by="second")
got = play("I look around.")
check("a second character's note comes after the remark, marked for them",
      None not in (where(got, SAID), where(got, T_DEED)) and where(got, SAID) < where(got, T_DEED) == len(got) - 1
      and row().get("second") == ["t_deed"], (got, row()))
del ws.player_of

# ---- a pane's command
only(t_cmd=own("turn_end", T_LATER))
ws.on_look = lambda i, t: real_look(ws, i, t)
real_command = ws.command
ws.command = lambda text: (remarked(), real_command(text))[1]
ws.store.save_notes_shown({})
n0 = len(SHOWN)
ws.play("#quests")
got = page(n0)
ws.command = real_command
check("a pane's command: the remark, then its end's note, last",
      None not in (where(got, SAID), where(got, T_LATER)) and where(got, SAID) < where(got, T_LATER) == len(got) - 1, got)

# ---- a fight's round
from engine import leveling                                                                          # noqa: E402
leveling.level_up(ws.player.character, 5)
ws.store.save_player(ws.player)
stub.a_CombatIntent = lambda u, k: {"kind": "defend"}


def begin(party=()):
    ws.player.party = [dict(m) for m in party]
    ws.store.save_player(ws.player)
    beast = ws.world.bestiary["wolf"]
    foe = combat.fighter_from_creature(beast, 2, "normal", "e1", "Wolf 1", "near")
    foe.behaviors["fearless"] = 1
    foe.hp = foe.max_hp = 10 ** 5
    foe.always_miss = True
    ws.combat = cs.CombatScene.begin(ws, beast, [foe], "It is on you:")
    ws.store.save_combat(ws.combat.to_json())
    return ws.combat.fight


def stop():
    ws.combat = None
    ws.store.save_combat(None)


only(t_round=own("round_end", T_ROUND))
begin()
real_round = ws.mentor_round
ws.mentor_round = lambda scene: (remarked(), real_round(scene))[1]
n0 = len(SHOWN)
ws.play("I guard.")
got = page(n0)
ws.mentor_round = real_round
check("a fight's round: the remark, then the round's note, last",
      None not in (where(got, SAID), where(got, T_ROUND)) and where(got, SAID) < where(got, T_ROUND) == len(got) - 1, got)
stop()

# ---- 2. the item notes: only at or under the row's share of health (a share of the test's own)
pack = [inventory.make_good("healing_draught", 2)]
foes = NS(duel=False, enemies=lambda: [1])


def free(share, hp):
    only(item_free={**ROWS["item_free"], "health_share": share})
    ws.store.save_notes_shown({})
    at = notes.At(fight=foes, fighter=NS(id="player", hp=hp, max_hp=100), pack=tuple(pack), pack_of=ME)
    return bool(notes.due(ws, "round_end", ME, at))


check("the table's share for both item notes is a half", ROWS["item_free"].get("health_share") == 0.5
      and ROWS["item_handed"].get("health_share") == 0.5, (ROWS["item_free"], ROWS["item_handed"]))
check("item_free: not above the row's share", not free(0.25, 26) and not free(0.5, 51))
check("item_free: at or under it", free(0.25, 25) and free(0.5, 50) and free(0.5, 1))

TOBB = {"id": "h1058", "name": "Tobb Reed", "role": "fighter", "level": 3}
only(item_handed={**ROWS["item_handed"], "health_share": 0.25})
ws.store.save_notes_shown({})
f = begin([TOBB])
ally = f.get("ally_h1058")
ws.player.character.inventory.append(inventory.make_good("healing_draught", 2))
for share, due in ((0.26, False), (0.25, True)):
    ally.max_hp, ally.hp = 1000, 1000 * share
    at = notes.At(fight=f, fighter=f.player, pack=tuple(pack), pack_of=ME)
    check(f"item_handed: an ally at {share} of their health, the row's share a quarter", bool(notes.due(ws, "round_end", ME, at)) == due)

# ---- 4. order_free waits while the fight waits for a word
only(order_free=dict(ROWS["order_free"]))
at = notes.At(fight=f, fighter=f.player)
check("order_free: due in a fight that waits for nothing", bool(notes.due(ws, "round_end", ME, at)))
waits, combat.Combat.waits_on_word = combat.Combat.waits_on_word, property(lambda self: True)
check("order_free: not while the fight waits for one word of theirs", not notes.due(ws, "round_end", ME, at))
combat.Combat.waits_on_word = property(lambda self: False)
check("order_free: due once it no longer does", bool(notes.due(ws, "round_end", ME, at)))
combat.Combat.waits_on_word = waits
stop()

# ---- 3. resting
WANT = 'Wounds close while you rest. Say "rest for an hour", or sleep in a bed for all of it.'
r = ROWS.get("resting") or {}
check("resting is a row of the table, on the turn's end, at under half health",
      (r.get("hangs"), r.get("reads"), r.get("health_share"), r.get("text")) == ("turn_end", "resting", 0.5, WANT), r)
if r:
    only(resting=dict(r))
    ws.on_look = lambda i, t: real_look(ws, i, t)
    ws.player.party = []

    def hurt(share, place="parth"):
        ws.combat = None
        ws.enter(place)
        ws.player.delve = None
        c = ws.player.character
        c.health = pools.maximum(c, "health") * share
        ws.store.save_player(ws.player)
        ws.store.save_notes_shown({})

    hurt(0.5)
    check("resting: not at half health", WANT not in play("I look around."))
    hurt(0.4)
    got = play("I look around.")
    check("resting: under half, in a safe place", got.count(WANT) == 1 and row().get(ME) == ["resting"], got)
    check("...once", WANT not in play("I look around."))
    hurt(0.4, "greywood")
    check("resting: not where a wait may bring something on them", WANT not in play("I look around.") and not row().get(ME), row())
    real_owns = ws.owns
    ws.owns = lambda mid: mid == "night_watch" or real_owns(mid)
    check("...but in the same place with a watch nothing gets past", WANT in play("I look around."))
    ws.owns = real_owns
    dungeon = next(p.id for p in ws.world.places.values() if p.type == "dungeon")
    hurt(0.4)
    ws.player.location = dungeon
    ws.player.delve = {"dungeon": "d1058", "floor": 0, "chamber": 0}
    ws.owns = lambda mid: mid == "night_watch" or real_owns(mid)
    at = notes.At()
    check("resting: not where the rest command itself refuses", ws.rest_barred() and not notes.due(ws, "turn_end", ME, at))
    ws.player.delve["rest"] = True
    check("...and due in a chamber it allows", not ws.rest_barred() and bool(notes.due(ws, "turn_end", ME, at)))
    ws.owns = real_owns
    ws.player.delve = None
    hurt(0.4)
    begin()
    check("resting: not in a fight", not notes.due(ws, "turn_end", ME, notes.At()))
    stop()
    hurt(0.4)
    hp0 = ws.player.character.health
    play("rest for an hour", [{"kind": "wait", "wait_minutes": 60}])
    check("what it says is true: an hour's rest closes wounds", ws.player.character.health > hp0, (hp0, ws.player.character.health))
    second = simlib.stood_beside(ws, "second", location="parth")
    second.character.health = 1
    ws.store.save_notes_shown({})
    check("resting is read for the character the turn is played by, and no other",
          not notes.due(ws, "turn_end", "second", notes.At()))
    del ws.player_of

# ---- the startup check holds the share
only(**ROWS)
check("the table passes the startup check", data_check.notes_problems() == [], data_check.notes_problems())
for label, val in (("no share", None), ("a share over one", 2), ("a share of nothing", 0), ("a word for a share", "half")):
    bad_row = {k: v for k, v in ROWS["item_free"].items() if k != "health_share"}
    got = data_check.notes_problems({"notes": {"a": bad_row if val is None else {**bad_row, "health_share": val}}})
    check(f"the startup check refuses {label}", any("health_share" in x for x in got), got)

g.close()
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
