"""(f887) Five plan repairs the owner ruled against are gone from the table (docs/design/77_engine_fault_fixes.md, fault 3; measured by
Codex's c250, the owner's rulings of 2026-12-06): grounded_item, to_the_named, drop_restatements, deal_then_word and gesture_only. Each
rewrote readings that were right: it sold the bandage the player said to keep, sent the order meant for Ken to the trapped merchant,
deleted a listen at the well, put a purchase before the words said first, and read the noun "bow" as a gesture. A misread is the
reader's, recorded in the corpus and counted live, never repaired (the approach review, 2026-11-17).
Held here: the table the scene's classes declare (plan_repairs.gather) holds none of the five, the scene runs that table, and the same
look finds one put back; for each of the five, a reading it rewrote runs as read, first on a line away from c250's, then on c250's own;
the rules kept still act (name_the_target, tidy_fields, scrub_markup, narrated_talk, move_to_present); and over every case of the
corpus offline, no rule of the table moves a step it is given (it may drop, fill or change one in place), as plan_repairs.py says.
Run: python tools/sim/repairs_dropped_887_test.py"""
import contextlib
import io
import shutil
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 1))
simlib.quiet_console()
from llm.contracts import ActionIntent
from scenes import plan_repairs
from scenes.world import WorldScene
from tools import interp_eval

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


GONE = ("grounded_item", "to_the_named", "drop_restatements", "deal_then_word", "gesture_only")


def put_back(scene_class) -> list[str]:
    """Which of the five the scene's classes declare, by rule or by method name, as gather reads every class of the scene."""
    return sorted({r.name for r in plan_repairs.gather(scene_class)} & set(GONE)) + sorted(g for g in GONE if hasattr(scene_class, g))


check("none of the five is declared by any class of the scene (plan_repairs.gather), nor a method of it", put_back(WorldScene) == [],
      put_back(WorldScene))
check("...the scene runs exactly that table, in its order, and the table is consistent",
      [r.name for r in WorldScene.REPAIR_TABLE] == [r.name for r in plan_repairs.gather(WorldScene)] and plan_repairs.problems(WorldScene) == [],
      ([r.name for r in WorldScene.REPAIR_TABLE], plan_repairs.problems(WorldScene)))
Back = type("Back", (WorldScene,), {"REPAIRS": (plan_repairs.Repair("deal_then_word", 165, "deal_then_word"),),
                                    "deal_then_word": lambda self, text, plan: None})
check("...and the same look finds one put back, by its row and its method", put_back(Back) == ["deal_then_word", "deal_then_word"], put_back(Back))

GUARD = {"id": "g1", "name": "Garran Holt", "role": "guard"}
CASES = [
    # ---- grounded_item: the reading's item stands, though the line names another thing in the pack
    ("grounded_item, away from c250", {"text": "I drop the food and hold on to my torch",
      "scene": {"place": "greywood", "pack": ["trail_ration", "torch"]},
      "plan": [{"kind": "drop", "item": "trail ration"}],
      "expect": {"kinds": ["drop"], "first": {"item": "trail ration"}}}),
    ("grounded_item, c250 work/30: the bandage kept", {"text": "Sell Meroina everything in my pack except the bandage.",
      "scene": {"place": "trading_square", "pack": ["trail_ration", "rope", "healing_draught", "bandage"],
                "present": [{"id": "meroina", "name": "Meroina Chase", "role": "merchant"}]},
      "plan": [{"kind": "sell", "target": "meroina", "item": "trail ration"}, {"kind": "sell", "target": "meroina", "item": "rope"},
               {"kind": "sell", "target": "meroina", "item": "healing draught"}],
      "expect": {"kinds": ["sell", "sell", "sell"], "steps": [{"item": "trail ration"}, {"item": "rope"}, {"item": "healing draught"}]}}),
    # ---- to_the_named: a talk the reading gave a companion stays theirs
    ("to_the_named, away from c250", {"text": "Tell me what you make of the guard, friend",
      "scene": {"place": "trading_square", "present": [GUARD], "party": [{"name": "Bram Voss"}]},
      "plan": [{"kind": "talk", "target": "hire:h0", "speech": "What do you make of the guard?"}],
      "expect": {"kinds": ["talk"], "first": {"target": "hire:h0"}}}),
    ("to_the_named, c250 work/41: Ken spoken to", {"text": "Ken, take the heavy end and I'll pull the merchant out.",
      "scene": {"place": "trading_square", "present": [{"id": "nenn", "name": "Nenn Locke", "role": "merchant"}], "party": [{"name": "Kennard Holt"}]},
      "plan": [{"kind": "talk", "target": "hire:h0", "speech": "Ken, take the heavy end and I'll pull the merchant out."},
               {"kind": "other", "target": "nenn", "summary": "I pull the merchant out"}],
      "expect": {"kinds": ["talk", "other"], "first": {"target": "hire:h0"}}}),
    # ---- drop_restatements: a step beside another is kept
    ("drop_restatements, away from c250", {"text": "I distract the merchant with talk of the weather and lift his purse",
      "scene": {"place": "trading_square", "present": [{"id": "m1", "name": "Osric Vane", "role": "merchant"}]},
      "plan": [{"kind": "talk", "target": "m1", "speech": "Fine weather we're having."}, {"kind": "steal", "target": "m1", "item": "purse"}],
      "expect": {"kinds": ["talk", "steal"]}}),
    ("drop_restatements, c250 work/67: the listen at the well kept", {"text": "Call down the well and listen for a voice besides my own.",
      "scene": {"place": "south_fields"},
      "plan": [{"kind": "talk", "speech": "Is anyone down there?"}, {"kind": "look", "summary": "listening for a voice from the well"}],
      "expect": {"kinds": ["talk", "look"]}}),
    # ---- deal_then_word: the deal stays after the words said before it
    ("deal_then_word, away from c250", {"text": "I tell the herbalist I found something odd and show her the silverleaf",
      "scene": {"place": "trading_square", "pack": ["silverleaf"], "present": [{"id": "e1", "name": "Mirel", "role": "herbalist"}]},
      "plan": [{"kind": "talk", "target": "e1", "speech": "I found something odd."}, {"kind": "show", "target": "e1", "item": "silverleaf"}],
      "expect": {"kinds": ["talk", "show"]}}),
    ("deal_then_word, c250 work/1: a purchase left after the words", {"text": "Halrich, two of your trail rations please.",
      "scene": {"place": "trading_square", "present": [{"id": "halrich", "name": "Halrich Locke", "role": "merchant"}]},
      "plan": [{"kind": "talk", "target": "halrich", "speech": "Two of your trail rations, please."}, {"kind": "buy", "ware": "trail_ration", "count": 2}],
      "expect": {"kinds": ["talk", "buy"], "steps": [{"target": "halrich"}, {"ware": "trail_ration"}]}}),
    # ---- gesture_only: a talk with no words is not made an act because a gesture's word is in the line
    ("gesture_only, away from c250", {"text": "I check with the merchant about the next wave of caravans",
      "scene": {"place": "trading_square", "present": [{"id": "m1", "name": "Osric Vane", "role": "merchant"}]},
      "plan": [{"kind": "talk", "target": "m1", "summary": "asking the merchant about the next caravans"}],
      "expect": {"kinds": ["talk"], "first": {"target": "m1"}}}),
    ("gesture_only, c250 work/55: 'bow' left a noun", {"text": "go see the hunter about a bow",
      "scene": {"place": "trading_square", "present": [{"id": "h1", "name": "Clarilde Oxham", "role": "hunter"}]},
      "plan": [{"kind": "talk", "target": "h1", "summary": "I go see the hunter about a bow"}],
      "expect": {"kinds": ["talk"], "first": {"target": "h1"}}}),
    # ---- the rules kept still act
    ("kept: name_the_target", {"text": "I hand the guard a bandage",
      "scene": {"place": "trading_square", "pack": ["bandage"], "present": [GUARD]},
      "plan": [{"kind": "give", "item": "bandage"}],
      "expect": {"kinds": ["give"], "first": {"target": "g1"}, "repairs": ["name_the_target"]}}),
    ("kept: tidy_fields", {"text": "I go talk to the smith about mending my sword",
      "scene": {"place": "trading_square", "present": [{"id": "s1", "name": "Odo", "role": "smith"}]},
      "plan": [{"kind": "talk", "destination": "s1", "speech": "Can you mend my sword?"}],
      "expect": {"kinds": ["talk"], "first": {"target": "s1"}, "repairs": ["tidy_fields"]}}),
    ("kept: scrub_markup", {"text": '*I lean on the bar* "Any rooms left tonight?"',
      "scene": {"place": "tilted_plough", "present": [{"id": "i1", "name": "Hollis", "role": "innkeeper"}]},
      "plan": [{"kind": "talk", "target": "i1", "speech": "*I lean on the bar* Any rooms left tonight?"}],
      "expect": {"kinds": ["talk"], "steps": [{"speech": "Any rooms left tonight?"}], "repairs": ["scrub_markup"]}}),
    ("kept: narrated_talk", {"text": "I chop firewood for the innkeeper all afternoon",
      "scene": {"place": "tilted_plough", "present": [{"id": "i1", "name": "Hollis", "role": "innkeeper"}]},
      "plan": [{"kind": "work", "target": "i1", "summary": "Chopping firewood for the innkeeper"},
               {"kind": "talk", "target": "i1", "speech": "I chop firewood for the innkeeper all afternoon"}],
      "expect": {"kinds": ["work"], "repairs": ["narrated_talk"]}}),
    ("kept: move_to_present", {"text": "I head over to the smith and ask what he charges for nails",
      "scene": {"place": "trading_square", "present": [{"id": "s1", "name": "Odo", "role": "smith"}]},
      "plan": [{"kind": "move", "destination": "trading_square", "summary": "heading over to the smith"},
               {"kind": "talk", "target": "s1", "speech": "What do you charge for nails?"}],
      "expect": {"kinds": ["talk"], "repairs": ["move_to_present"]}}),
]
bench = interp_eval.Bench(save="repairs_dropped_887")
try:
    for label, case in CASES:
        case = dict(case, name=label, expect={"handled_by": "interpret", **case["expect"]})
        with contextlib.redirect_stdout(io.StringIO()):
            got = bench.run(case)
        wrong = interp_eval.judge(got, case["expect"])
        check(f"{label}: {case['text']!r} runs as read" if not label.startswith("kept") else f"{label}: {case['text']!r}",
              not wrong, wrong + [f"steps {got['steps']}", f"repairs {got['repairs']}"])
finally:
    bench.close()

# ---- (f887) no repair reorders the steps read: each rule of the table, watched over the whole corpus offline
MOVED: dict = {}
NOW = [""]


def moves(before: list, after: list) -> bool:
    """Whether a rule moved a step: the steps it kept are not in the order it was given them, or it put in more than it took out."""
    at = {id(a): i for i, a in enumerate(before)}
    kept = [at[id(a)] for a in after if id(a) in at]
    return kept != sorted(set(kept)) or len(after) - len(kept) > len(before) - len(set(kept))


def watched(rule: str, fn):
    def run(text, plan):
        before = list(plan)
        out = fn(text, plan)
        if moves(before, list(plan if out is None else out)):
            MOVED.setdefault(rule, []).append((NOW[0], [a.kind for a in before], [a.kind for a in (plan if out is None else out)]))
        return out
    return run


a, b, c = ActionIntent(kind="talk", target="s1", speech="x"), ActionIntent(kind="sell", target="s1", item="hide"), ActionIntent(kind="look")
check("(the watch sees a step moved, a step added and a reversal, and passes a drop, a fill and a step changed in place)",
      moves([a, b], [b, a]) and moves([a], [a, c]) and moves([a, b, c], [c, b]) and not moves([a, b, c], [a, c])
      and not moves([a, b], [ActionIntent(kind="work"), b]) and not moves([a, b], [a, b]))
cases = interp_eval.load_cases()
bench = interp_eval.Bench(save="repairs_dropped_887")
calls = [0]
try:
    last = WorldScene.REPAIR_TABLE[-1].method
    setattr(bench.ws, last, watched("a stand-in that reverses", lambda text, plan: plan[::-1]))
    NOW[0] = "a_word_then_a_sale_runs_in_the_order_said"
    with contextlib.redirect_stdout(io.StringIO()):
        bench.run(next(x for x in cases if x["name"] == NOW[0]))
    seen = MOVED.pop("a stand-in that reverses", [])
    delattr(bench.ws, last)
    check("(...and, put in a rule's place on the bench, catches one that reverses a line's two steps)",
          [s[1:] for s in seen] == [(["talk", "sell"], ["sell", "talk"])], seen)
    for r in WorldScene.REPAIR_TABLE:
        fn = getattr(bench.ws, r.method)
        setattr(bench.ws, r.method, watched(r.name, lambda text, plan, fn=fn: (calls.__setitem__(0, calls[0] + 1), fn(text, plan))[1]))
    for case in cases:
        NOW[0] = case["name"]
        with contextlib.redirect_stdout(io.StringIO()):
            bench.run(case)
finally:
    bench.close()
check(f"over the {len(cases)} cases of the corpus offline, no rule of the table moves a step it is given: a repair may drop, fill or "
      "change a step in place, never reorder the steps read (scenes/plan_repairs.py)", calls[0] > len(cases) and not MOVED, (calls[0], MOVED))
shutil.rmtree(simlib.saves_path("repairs_dropped_887"), ignore_errors=True)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
