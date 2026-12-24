"""(f936) A saved question the game can no longer read is let go quietly, and the next line is read as an ordinary line (pillar 7: no
crash on the next line; pillar 1). The owner's ruling for Stage 0's pre-step: no campaign begun with a trial switch on needs to stay
playable, so a question such a trial saved is dropped, never answered and never shown. The class: a kept `clarify` question whose data
lacks what an ordinary clarification is read with (`text` and `question`, strings) while no reader switched on knows its shape. Six
writers save such a shape today (the literal saved value of each is copied below from its writer, not made by running it):
- scenes/contract_turn.py prepare's offer: {"action_contract": {...}}            (c208, the save's contract enrolment)
- scenes/contract_program.py _offer: {"action_program": {...}}                   (c209, the save's contract enrolment)
- scenes/offer_controls.py _ask: {"prepared_offers": {...}}                      (c205, the offer trial, outside a contract save)
- scenes/quest_handover.py preview: {"quest_handover": True, "actor", ...}       (c204, deed rules)
- scenes/purchase_declaration.py ask_choice: {"question", "purchase_choice", ...} (c182, verify_purchase_authority)
- scenes/deed_first.py execute: {"deed_first": True}                             (deed rules, outside a contract save)
Held here, for each, with shipped switches:
- the question written into a live save, an ordinary line typed: no exception, no crash-log entry, no retry line, the line plays as
  an ordinary line (its walk commits), the question is gone from the save, nothing about it is shown;
- the question written into a save that is closed and opened again: the opening does not ask it again, the save no longer holds it,
  and the next line plays as an ordinary line;
- a shape no writer makes (a sixth, unknown) is let go the same way: the rule is the shape, never a list of the trials;
- an ordinary saved clarification still works as on main: the line is read as its answer;
- with a trial's switch on, exactly the shapes its reader takes up are kept (the reader's own condition), and the hand-over reaches
  its handler; a shape whose reader is off is let go on the full path even while another trial is on (an offer list under deed rules
  alone, a deed-first question in a contract save); rule 8: another character's question is not touched.
Run: python tools/sim/stale_question_936_test.py"""
import sys
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 936)
simlib.install(stub)
SHOWN = simlib.quiet_console()
import ui.console as uc                                                                   # noqa: E402
uc.put("status_block", lambda *a, **k: None)
import config                                                                             # noqa: E402
from core import paths                                                                    # noqa: E402
from engine import failures, questions                                                    # noqa: E402
from engine import inventory as inv                                                       # noqa: E402

bad = []


def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok:
        bad.append(n)


SQUARE = "trading_square"
RETRY = set(failures.F.get("turn_not_taken") or []) | set(failures.F.get("turn_not_possible") or [])
LET_GO = set(questions.Q["dropped"]) | set(questions.Q["dropped_open"])


def shapes(acting):
    """Each writer's saved question: the outer question it asks, and its data exactly as the writer saves it."""
    quote = dict(actor=acting, place="parth", seller="merchant_1", kind="item", key="rope", count=1, unit_price=30)
    return {
        "action_contract": ("Choose 1 from list 4 · Give the rope to Hal\nType the choice shown, or 'No' to decline.",
                            {"action_contract": dict(actor=acting, selection="Choose 1 from list 4", goal={"method": "give"},
                                                     terms={"item": "rope"}, submission=[{"kind": "give"}], expires=900)}),
        "action_program": ("Choose 1 from list 4 · (1) take the rope\nType the choice shown, or 'No' to decline.",
                           {"action_program": dict(version=1, actor=acting, plan=[], source="take the rope", cursor=0,
                                                   options=[dict(selection="Choose 1 from list 4", steps=[], digest="d")],
                                                   submission=[], expires=900)}),
        "prepared_offers": ("Choose 1 from list 4 · Sell the rope\nType the choice shown, or 'No' to decline.",
                            {"prepared_offers": {"actor": acting, "offer_op": "op1", "rows": [
                                {"label": "Sell the rope", "selection": "Choose 1 from list 4", "terms": {"item": "rope"}}],
                                "page": 0, "next": False, "catalog": "c"}}),
        "quest_handover": ("Give 1 rope to Hal to complete 'Rope' for 3 silver and 10 XP? Type 'Settle offer 4' to accept or 'No' to decline.",
                           {"quest_handover": True, "actor": acting, "selection": "Settle offer 4", "offer_op": "op1",
                            "terms": {"lots": [["u1", 1]]}}),
        "purchase_choice": ("The rope is thirty copper. Buy it?",
                            {"question": "The rope is thirty copper. Buy it?", "purchase_choice": quote}),
        "deed_first": ("Which of them do you mean?", {"deed_first": True}),
        "unknown_sixth": ("Pick a lantern: 1 or 2.", {"lantern_vote": {"actor": acting, "rows": [1, 2]}}),     # made by no writer
    }


def keep(store, acting, question, data):
    store.save_question({"kind": "clarify", "question": question, "speaker": "", "turn": store.meta.turn, "data": data}, acting)


def crash_size():
    p = paths.logs() / "crash.log"
    return p.stat().st_size if p.exists() else 0


def walk(ws, to):
    """One ordinary line: a walk, as a bare command (a line opening on "I" is a deed of its own and lets any question go first, f713).
    Returns (error, stood, location)."""
    stub.plan = [{"kind": "move", "destination": to}]
    err = None
    try:
        ws.play(f"Head over to the {to.replace('_', ' ')}.")
    except Exception as e:                                        # noqa: BLE001
        err = f"{type(e).__name__}: {e}"
    finally:
        stub.plan = None
    return err, ws.stood, ws.player.location


def about(question, data):
    """The words of the question as the player would see them, to look for in what was shown."""
    words = [question.splitlines()[0]] + [str(data.get("question") or "")]
    return [w for w in words if w]


for name in ("action_contract", "action_program", "prepared_offers", "quest_handover", "purchase_choice", "deed_first", "unknown_sixth"):
    g = simlib.campaign(f"stale_936_{name}", seed=936, location="parth", minutes=240)
    ws = g.scene
    ws.enter("parth")
    simlib.notes_seen(ws)
    acting, home = ws.acting, ws.player.location
    question, data = shapes(acting)[name]
    # ---- the live save: the question stands, a line is typed
    keep(g.store, acting, question, data)
    SHOWN.clear()
    before = crash_size()
    err, stood, where = walk(ws, SQUARE)
    shown = [t for _, t in SHOWN]
    check(f"{name}: live, an ordinary line raises nothing and leaves nothing in the crash log",
          err is None and not ws.last_crash and crash_size() == before, (err, ws.last_crash, ws.last_failure))
    check(f"{name}: ...the line plays as an ordinary line: the walk commits", stood is True and where == SQUARE, (stood, where))
    check(f"{name}: ...the question is gone from the save", g.store.load_question(acting) is None, g.store.load_question(acting))
    check(f"{name}: ...nothing about it is shown: no retry line, no let-go line, no 'Kept.', not its words",
          not (set(shown) & (RETRY | LET_GO | {"Kept."})) and not any(w in t for w in about(question, data) for t in shown), shown[-6:])
    # ---- the save closed on it, then opened with shipped switches
    keep(g.store, acting, question, data)
    SHOWN.clear()
    ws = g.reopen()
    shown = [t for _, t in SHOWN]
    check(f"{name}: reopened, the opening does not ask it again", not any(w in t for w in about(question, data) for t in shown), shown[-6:])
    check(f"{name}: ...and the save no longer holds it", g.store.load_question(acting) is None, g.store.load_question(acting))
    before = crash_size()
    SHOWN.clear()
    err, stood, where = walk(ws, home)
    shown = [t for _, t in SHOWN]
    check(f"{name}: ...the next line plays as an ordinary line, nothing about the question shown",
          err is None and not ws.last_crash and crash_size() == before and stood is True and where == home
          and not (set(shown) & (RETRY | LET_GO | {"Kept."})), (err, ws.last_failure, stood, where, shown[-6:]))
    ws = g.reopen()
    check(f"{name}: ...and opened once more, still gone", g.store.load_question(acting) is None, g.store.load_question(acting))
    g.close()

# ---- an ordinary saved clarification is read as before: the line is its answer
g = simlib.campaign("stale_936_ordinary", seed=936, location="parth", minutes=240)
ws = g.scene
ws.enter("parth")
simlib.notes_seen(ws)
acting = ws.acting
seen = []
plain = stub.a_ActionPlan
stub.a_ActionPlan = lambda u, k: (seen.append(" ".join(str(m.get("content", "")) for m in k["messages"])), plain(u, k))[1]
keep(g.store, acting, "Where to?", {"text": "I head off somewhere", "question": "Where to?"})
SHOWN.clear()
err, stood, where = walk(ws, SQUARE)
check("ordinary: a saved clarification with text and question is read as its answer, as on main",
      err is None and stood is True and where == SQUARE and any("I head off somewhere" in u and "Where to?" in u for u in seen),
      (err, stood, where, [u[:200] for u in seen]))
check("ordinary: ...and is spent by the answer", g.store.load_question(acting) is None, g.store.load_question(acting))
keep(g.store, acting, "", {"text": "", "question": "", "material_actor": acting})
check("ordinary: an ordinary question with empty words (a failed ask, a material scope) is never taken for an unreadable one",
      callable(getattr(ws, "unread_question", None)) and not ws.unread_question(g.store.load_question(acting)))
g.store.clear_question(acting)
stub.a_ActionPlan = plain

# ---- a trial's switch on: its question is kept for its handler
check_fn = getattr(ws, "unread_question", None)
check("the rule is the scene's one test of a kept question", callable(check_fn))
if callable(check_fn):
    S = shapes(acting)
    asked = lambda n: {"kind": "clarify", "question": S[n][0], "data": S[n][1]}
    check("shipped switches: every one of the six shapes and the unknown one is unreadable",
          all(check_fn(asked(n)) for n in S), [n for n in S if not check_fn(asked(n))])
    check("...a question of another kind (a fork, a sale) is never this rule's", not check_fn({"kind": "fork", "data": {}}))
    was = (g.store.contract_pilot, config.DEED_FIRST_TRIAL, config.PREPARED_OFFER_TRIAL, inv.RULES.get("verify_purchase_authority"))
    try:
        # each switch keeps exactly the shapes its reader takes up (the reader's own condition), and no other
        def kept(**on):
            g.store.contract_pilot = on.get("pilot", False)
            config.DEED_FIRST_TRIAL, config.PREPARED_OFFER_TRIAL = on.get("deed", False), on.get("offers", False)
            inv.RULES["verify_purchase_authority"] = on.get("verify", False)
            out = {n for n in S if not check_fn(asked(n))}
            g.store.contract_pilot, config.DEED_FIRST_TRIAL, config.PREPARED_OFFER_TRIAL = was[:3]
            inv.RULES["verify_purchase_authority"] = was[3]
            return out
        for on, want in (({"pilot": True}, {"action_contract", "action_program"}),
                         ({"deed": True}, {"deed_first", "quest_handover"}),
                         ({"offers": True}, {"deed_first", "prepared_offers", "quest_handover"}),
                         ({"pilot": True, "deed": True}, {"action_contract", "action_program", "quest_handover"}),
                         ({"pilot": True, "offers": True}, {"action_contract", "action_program", "quest_handover"}),
                         ({"verify": True}, {"purchase_choice"})):
            got = kept(**on)
            check(f"switches {sorted(on)} keep only the shapes their readers take up: {sorted(want)}", got == want, sorted(got))
        # the hand-over's own handler still takes its answer: 'No' is declined with its own word, as today
        config.DEED_FIRST_TRIAL = True
        keep(g.store, acting, *S["quest_handover"])
        SHOWN.clear()
        ws.halted = False
        ws.handle("No")
        check("deed rules on: the hand-over question reaches its handler ('No' is its answer, 'Kept.'), and is spent",
              ("note", "Kept.") in SHOWN and g.store.load_question(acting) is None, (SHOWN[-4:], g.store.load_question(acting)))
    finally:
        g.store.contract_pilot, config.DEED_FIRST_TRIAL, config.PREPARED_OFFER_TRIAL = was[:3]
        inv.RULES["verify_purchase_authority"] = was[3]

# ---- rule 8: one character's line lets go only their own question
other = simlib.stood_beside(ws, "another")
keep(g.store, "another", *shapes("another")["deed_first"])
keep(g.store, acting, *shapes(acting)["unknown_sixth"])
err, stood, where = walk(ws, "parth" if ws.player.location == SQUARE else SQUARE)
check("rule 8: the acting character's unreadable question goes with their line, the other character's stays for them",
      err is None and stood is True and g.store.load_question(acting) is None
      and (g.store.load_question("another") or {}).get("data") == {"deed_first": True},
      (err, stood, g.store.load_question(acting), g.store.load_question("another")))
g.store.clear_question("another")
del ws.player_of
g.close()

# ---- the full path under trial switches: a shape whose reader is off is let go even while another trial is on
def switched(name, shape, deed=False, offers=False, pilot=False):
    """A save (enrolled in the contract trial when `pilot`) holding `shape`'s question, an ordinary line typed with those switches."""
    was = (config.ACTION_CONTRACT_PILOT, config.DEED_FIRST_TRIAL, config.PREPARED_OFFER_TRIAL)
    try:
        config.ACTION_CONTRACT_PILOT = pilot
        g = simlib.campaign(name, seed=936, location="parth", minutes=240)
        config.ACTION_CONTRACT_PILOT = was[0]
        config.DEED_FIRST_TRIAL, config.PREPARED_OFFER_TRIAL = deed, offers
        ws = g.scene
        ws.enter("parth")
        simlib.notes_seen(ws)
        keep(g.store, ws.acting, *shapes(ws.acting)[shape])
        SHOWN.clear()
        before = crash_size()
        err, stood, where = walk(ws, SQUARE)
        shown = [t for _, t in SHOWN]
        return (g.store.contract_pilot, err, ws.last_crash or crash_size() != before, stood, where, g.store.load_question(ws.acting),
                sorted(set(shown) & (RETRY | LET_GO | {"Kept."})), ws.last_failure if ws.last_crash else ""), g
    finally:
        config.ACTION_CONTRACT_PILOT, config.DEED_FIRST_TRIAL, config.PREPARED_OFFER_TRIAL = was


got, g = switched("stale_936_offers_under_deed", "prepared_offers", deed=True)
check("deed-first on, offer trial off: a kept offer list is let go and the line plays as an ordinary line (no KeyError)",
      got == (False, None, False, True, SQUARE, None, [], ""), got)
g.close()
got, g = switched("stale_936_deed_in_contract", "deed_first", deed=True, pilot=True)
check("a contract campaign with deed rules on: a kept deed-first question is let go and the line plays, nothing shown of it",
      got[0] is True and got[1] is None and not got[2] and got[3] is True and got[5] is None and not got[6] and not got[7], got)
g.close()

check("nothing of it stays in the process", simlib.residue() == {}, simlib.residue())
print("\nALL PASS" if not bad else "\nFAILED: " + ", ".join(bad), file=sys.__stdout__)
sys.exit(1 if bad else 0)
