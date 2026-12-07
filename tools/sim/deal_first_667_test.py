"""(f667) The priestess and the receipt (docs/design/21_play_faults_plan.md, D5; found in play: docs/play/2026-11-15_play_findings.md 2.9:
the priestess refused the receipt, the game printed "delivered", and she then said it was delivered earlier; the same with the watch
captain). (f887) The deal-first repair this test was written for (deal_then_word, f417 and f667) was dropped by the owner's ruling of
2026-12-06: the steps run in the order read, so the priestess answers before the receipt reaches her, until a talk's reply knows the
line's later steps (a planned follow-up). Held here: the words, then the thing handed over, run in that order, the give named to the
one spoken to or to no one; beside two people spoken to, a give with no one named stays where it is; and through the real turn, a give
with no one named, after words to the priest, reaches the one spoken to (the talk made them the partner, on_give's own rule) and
delivers the receipt.
Run: python tools/sim/deal_first_667_test.py"""
import shutil
import sys
sys.path.insert(0, ".")
import simlib
simlib.install(simlib.Stub("warrior", 1))
simlib.quiet_console(("narrate", "say", "note", "ledger", "npc_says", "dialogue"))
from tools import interp_eval

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


cases = {c["name"]: c for c in interp_eval.load_cases()}
NAMES = ["a_thing_handed_over_after_the_words_runs_in_the_order_said", "a_thing_handed_over_with_no_one_named_beside_two_spoken_to_stays"]
check("the corpus holds the cases", all(n in cases for n in NAMES))
out = interp_eval.evaluate([cases[n] for n in NAMES if n in cases], quiet=True, save="deal_first_667")
check("2.9: (f887) the thing handed over runs after the words, in the order said, and stays put beside two", not out["wrong"], out["wrong"])
named = dict(cases[NAMES[0]], name="named", plan=[{"kind": "talk", "target": "p1", "speech": "Done."}, {"kind": "give", "target": "p1", "item": "receipt"}])
out = interp_eval.evaluate([named], quiet=True, save="deal_first_667")
check("...and a give named to them runs after the words too (f887: no repair puts the deal first)", not out["wrong"], out["wrong"])
BARE = [{"kind": "talk", "target": "p1", "speech": "The work is done."}, {"kind": "give", "item": "receipt"}]
bare = dict(cases[NAMES[0]], name="bare", plan=BARE,
            expect={"handled_by": "interpret", "kinds": ["talk", "give"], "steps": [{"target": "p1"}, {"target": ""}]})
out = interp_eval.evaluate([bare], quiet=True, save="deal_first_667")
check("...and a give with no one named runs after the words as read: no repair moves it or names its taker",
      not out["wrong"] and not out["repairs"], (out["wrong"], out["repairs"]))

# ---- the same reading through the real turn: the give with no one named reaches the one the words were said to
import config
from core.models import KeyItem
from engine import refusals
turn_stub = simlib.Stub("warrior", 1)
held = simlib.install(turn_stub)                 # (f887) the bench's stub stays installed after evaluate: this one answers the turn
config.AUDIT_ENABLED = False                     # (f887) the reading runs as given, with no second reading
g = simlib.campaign("deal_first_667_turn", cls="warrior", seed=667, location="parth_temple", minutes=480)
ws = g.scene
ws.enter("parth_temple")
priest = next((n for n in ws.present if n.role == "priest"), None)
check("(the temple's priest is in at this hour, and someone else beside them)", priest is not None and len(ws.present) > 1,
      [(n.id, n.role) for n in ws.present])
if priest is not None:
    c = ws.player.character
    c.key_items.append(KeyItem(id="receipt", name="Receipt", description="a signed receipt for the work", kind="quest", source="the guild",
                               for_whom=priest.name))
    g.store.save_player(ws.player)
    ORDER = []
    real_talk, real_give = type(ws).on_talk, type(ws).on_give
    ws.on_talk = lambda intent, text, **k: (ORDER.append(("talk", intent.target, getattr(ws.partner, "id", None))), real_talk(ws, intent, text, **k))[1]
    ws.on_give = lambda intent, text, **k: (ORDER.append(("give", intent.target, getattr(ws.partner, "id", None))), real_give(ws, intent, text, **k))[1]
    turn_stub.plan = [dict(BARE[0], target=priest.id), dict(BARE[1])]
    n_ref = len(refusals.SESSION)
    ws.turn("I tell the priestess the work is done and hand her the receipt")
    give = next((o for o in ORDER if o[0] == "give"), None)
    check("through the turn, the words to the priest run first, then the give", bool(ORDER) and ORDER[0][:2] == ("talk", priest.id) and give is not None
          and ORDER.index(give) > 0, ORDER)
    check("...the give carries no one named, and reaches the one the words were said to: the partner the talk made", give is not None
          and give[1] == "" and give[2] == priest.id, give)
    check("...and the receipt is delivered to the priest, nothing refused", not any(k.id == "receipt" for k in ws.player.character.key_items)
          and any(f"Delivered Receipt to {priest.name}" in h for h in ws.player.character.item_history) and not refusals.SESSION[n_ref:],
          (ws.player.character.item_history[-2:], refusals.SESSION[n_ref:]))
g.close()
held()
shutil.rmtree(simlib.saves_path("deal_first_667_turn"), ignore_errors=True)
shutil.rmtree(simlib.saves_path("deal_first_667"), ignore_errors=True)
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
