"""(f1090) In a fight, a line that the fight's reader takes as said to somebody who fights beside the character is theirs to answer, whether or
not the words themselves set a name off. The owner's hunt of 2026-12-27 typed "What do we do now Maren?": the reader named her, the words
have no comma, so nobody heard it, and it was answered as words at the troll. Played on the mentor's troll fight, and
on a guard who has come into it beside the character.
Run: python tools/sim/ally_hears_1090_test.py"""
import io
import sys
from types import SimpleNamespace as NS
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 1090)
simlib.install(stub)
CHOICE = [{"kind": "defend"}]
stub.bot = NS(combat_choice=lambda: dict(CHOICE[0]))
stub.a_Narration = lambda u, k: {"text": "The fight goes on."}
simlib.quiet_console()
from npc.models import NPC                                                                           # noqa: E402
from engine import combat, mentor                                                                            # noqa: E402
sys.stdout = io.StringIO()
BAD = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        BAD.append(n)


g = simlib.campaign("ally1090", "warrior", seed=5, location="greywood", never_mentor=False)
w = g.scene
w.open_world()
simlib.notes_seen(w)
w.mentor_put(w.mentor_record(), "greywood")
mentor.set_stage(w.player, "harvest")
w.begin_going_along(w.acting, mentor.ID, ["parth", "greywood"], "guild_house")
assert w.mentor_troll_comes("skinned")
ANSWERED, real_talk = [], type(w).on_talk
type(w).on_talk = lambda self, intent, text, *a, **k: ANSWERED.append((intent.target, text))


def said(line, target, kind="talk"):
    """Who answered the line, read as this kind and said to this target, and whether a round went by."""
    n, was = len(ANSWERED), w.combat.fight.round
    CHOICE[0] = {"kind": kind, "target": target, "approach": "persuade" if kind == "talk" else ""}
    w.turn(line)
    CHOICE[0] = {"kind": "defend"}
    return [t for t, _ in ANSWERED[n:]], w.combat.fight.round - was


her = w.combat.fight.mentor_ally.id
foe = w.combat.fight.enemies()[0].id
check("a question that ends on her name with no comma is hers, and costs no round", said("What do we do now Maren?", her) == ([mentor.ID], 0))
check("...so is one the reader takes as hers that names nobody", said("What on earth is that?", her) == ([mentor.ID], 0))
check("...with the comma it is hers as before", said("What do we do now, Maren?", "") == ([mentor.ID], 0))
check("words at the beast are not hers", said("Get back, you ugly brute!", foe)[0] == [])
check("a deed that names her is no word to her", said("I stand behind Maren", her, kind="defend")[0] == [])
odo = NPC(id="odo1090", name="Odo Fenn", people="human", role="guard", location="greywood", traits=[], trust=50)
w.store.save_npc(odo)
w.present.append(odo)
beside = combat.Fighter(id=odo.id, name=odo.name, side="ally", level=5, attrs={a: 12 for a in combat.ATTRIBUTES}, hp=900, max_hp=900, stamina=100,
                        max_stamina=100, mana=10, max_mana=10, weapon_damage=5, weapon_attrs=["strength"], hold=2)
w.combat.fight.fighters.append(beside)
w.store.save_combat(w.combat.to_json())
check("a guard who fights beside them hears what is meant for him, and not the mentor", said("Can you hold it Odo?", odo.id) == ([odo.id], 0), ANSWERED[-1:])
w.combat.fight.get(odo.id).hp = 0
w.store.save_combat(w.combat.to_json())
check("...and answers nothing once he is down", said("Can you hold it Odo?", odo.id)[0] == [], ANSWERED[-1:])
type(w).on_talk = real_talk
g.close()
print(f"\n{'FAILED: ' + str(len(BAD)) if BAD else 'ALL PASS'}", file=sys.__stdout__)
sys.exit(1 if BAD else 0)
