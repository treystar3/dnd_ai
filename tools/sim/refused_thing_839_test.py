"""(f839) A ruling never makes what the same line's step was refused or failed to get (doc 42 step 1h, row H6; doc 46 section A).

One typed line can hold a step the game refuses or that fails (a theft that finds nothing, a ware not sold, a person not here) and an
act the ruling reads. A refusal's row (scenes/world.py refuse()) keeps what the running step was after (its item, ware and target, as
the step holds them, and whose step it was); a step that tried for a thing and did not get it, and wrote no row, leaves the same mark
through one function beside it (world.py failed(): a `failed` row with no telling of its own, the handler having told it). The act
ruling's request is given those rows of the acting character's turn under a heading of its own (act.yaml earlier), and is byte for byte
what it was on a line with none. Whatever the ruling answers, the engine never makes a need (a thing or a person) that matches such a
row by the game's own matcher (engine/objects.py find): the act is refused by the road a lacking good takes, quietly, the first
reason already told; the narrator is never told it works or that the world now holds the thing. A theft's brief never carries the
model's reason for its verdict. Doc 45 rule 8: one case is run for a second character.
Run: python tools/sim/refused_thing_839_test.py"""
import sys
import types
sys.path.insert(0, ".")
import simlib
stub = simlib.Stub("warrior", 839)
simlib.install(stub)
stub.a_AuditVerdict = lambda u, k: {"matches": True, "reason": "it matches"}   # (f845) the stand-in agrees: its default no to every plan now stands on a repeated purchase
shown = simlib.quiet_console()
from engine import act, checks, law, ledger, objects, operation, pulse, targets
from llm.contracts import ActionIntent as A
from npc.models import NPC

bad = []
def check(n, ok, x=""):
    print(("ok   " if ok else "FAIL ") + n, "" if ok else x, file=sys.__stdout__)
    if not ok: bad.append(n)


PLACE = "tilted_plough"
g = simlib.campaign("refused_thing_839", seed=839, location=PLACE, minutes=60)
ws, store = g.scene, g.store
ws.enter(PLACE)
with ws.operation("test", "a world that has begun"):
    store.save_world_state({**pulse.empty_state(ws.minutes), **(store.load_world_state() or {})})
checks.roll = lambda odds, rng=None, c=None: ("success", 1)
law.notices = lambda *a, **k: False                      # nobody sees: what is under test is the ruling, not the watch
law.fights_back = lambda *a, **k: False
from engine import routines
routines.away = lambda *a, **k: False

ASKED: list[str] = []                                    # the act ruling's requests, in order
TOLD: list[str] = []                                     # the narrator's requests, in order
RULE = [None]
def act_ruling(u, k):
    ASKED.append(str(k["messages"][-1]["content"]))
    return RULE[0] or {"sense": "cost", "why": "", "needs": [], "requires": [], "uses": [], "changes": []}
stub.a_ActRuling = act_ruling
real_narration = stub.a_Narration
def narration(u, k):
    TOLD.append(" ".join(str(m.get("content", "")) for m in k["messages"]))
    return real_narration(u, k)
stub.a_Narration = narration
VERDICT = [{"plausible": False, "reason": "weapons and armor"}]
stub.a_ObjectVerdict = lambda u, k: VERDICT[0]

made = [0]
def person(name: str, role: str = "farmer", where: str = PLACE, epithet: str = "") -> NPC:
    made[0] += 1
    n = NPC(id=f"r{made[0]}", name=name, people="human", role=role, location=where, traits=[], epithet=epithet)
    store.save_npc(n)
    return n


def scene(*people) -> None:
    with ws.operation("test", "the people here") as op_:
        ps = store.load_place(PLACE)
        ps.residents = [p.id for p in people]
        store.save_place(ps)
        ws.residents = [store.load_npc(p.id) for p in people]
        ws.refresh_present()
    assert op_.state == "committed"
    ws.partner, ws.last_spoken, ws.convo = None, None, []


def need(kind: str, name: str, what: str = "", where: str = "", role: str = "") -> dict:
    return {"sense": "cost", "why": "it takes some doing", "stakes": {"check": "strength", "hard": "fair"},
            "needs": [{"kind": kind, "name": name, "what": what or f"{name}, as it would be", "where": where, "role": role}],
            "works": "You do it, and it comes to something.", "changes": []}


def line(text: str, plan: list, rule=None) -> dict:
    stub.plan = plan
    RULE[0] = rule
    ASKED.clear(); TOLD.clear()
    at = len(shown)
    ws.turn(text)
    stub.plan = None
    return {"rows": list(ledger.last()), "page": [t for _, t in shown[at:]], "asked": list(ASKED), "told": list(TOLD)}


def lying(word: str) -> list:
    return [o for o in objects.here(store, PLACE, ws.minutes) if word in o.name]


def rows(got, kind):
    return [r for r in got["rows"] if r.get("kind") == kind]


EARLIER = (act.A.get("earlier") or {}) if isinstance(act.A, dict) else {}
HEAD = EARLIER.get("heading") or "\x00no heading in act.yaml\x00"
check("the heading of the ruling's feed lives in data (act.yaml earlier), checked at startup",
      bool(EARLIER.get("heading")) and act.problems() == [], (EARLIER, act.problems()))
broken = []
for spoilt in ({**EARLIER, "heading": ""}, {**EARLIER, "not_made": "no thing named"}, {k: v for k, v in EARLIER.items() if k != "failed"},
               {**EARLIER, "not_found": "no one named"}):
    act.A["earlier"] = spoilt
    broken.append(any("earlier" in p for p in act.problems()))
act.A["earlier"] = EARLIER
check("...and a broken feed is named by the start-up check (no heading; a reason with no {thing}, or for a person with no {who}; "
      "a kind of row with no word)",
      broken == [True, True, True, True], broken)

# ---------------------------------------------------------------- A. the finding: a theft that finds nothing, then a forced talk
smith = person("Bea Lockhope", "farmer", epithet="the armorer")
scene(smith)
before = len(lying("breastplate"))
from engine import refusals
logged_at = len(refusals.SESSION)
got = line("I tear the best steel breastplate off her rack and strap it on. \"I'm taking this. Try and stop me.\"",
           [{"kind": "steal", "item": "steel breastplate", "target": smith.id, "force": True, "summary": "steal the steel breastplate"},
            {"kind": "talk", "target": smith.id, "force": True, "speech": "I'm taking this. Try and stop me.",
             "summary": "threaten the armorer while taking the armor"}],
           need("thing", "the breastplate", "a heavy piece of steel armor", "from the armorer's rack"))
fail_rows = rows(got, "failed")
check("A. the theft that found nothing leaves a `failed` row of the acting character's, with what it was after",
      len(fail_rows) == 1 and fail_rows[0].get("of") == ws.acting and (fail_rows[0].get("after") or {}).get("item") == "steel breastplate"
      and fail_rows[0].get("step") == "steal", got["rows"])
check("A. ...a row with no telling of its own: the theft's brief already tells it", fail_rows and not fail_rows[0].get("say"), fail_rows)
check("A. the ruling was asked, and its request names the earlier failure under the heading",
      len(got["asked"]) == 1 and HEAD in got["asked"][0] and "steel breastplate" in got["asked"][0].split(HEAD, 1)[-1],
      got["asked"][-1][-900:] if got["asked"] else "no ruling asked")
check("A. no breastplate is made: nothing lying here, no `made` row", len(lying("breastplate")) == before and not rows(got, "made"),
      (lying("breastplate"), rows(got, "made")))
told_all = " ".join(got["told"])
check("A. the narrator is told neither that the attempt WORKS nor that THE WORLD NOW HOLDS anything",
      "WORKS" not in told_all and "THE WORLD NOW HOLDS" not in told_all, told_all[-1500:])
refused = rows(got, "refused")
check("A. the act is refused, by the refusal's row, as a lacking good is", len(refused) == 1 and refused[0].get("step") == "talk"
      and refused[0].get("of") == ws.acting, got["rows"])
check("A. the act's reason, for a thing, is act.yaml's not_made in the world's words",
      refused and refused[0].get("why") == EARLIER.get("not_made", "\x00").format(thing="the breastplate"), refused)
check("A. the page is given no second telling: no note of the refusal beyond the theft's own",
      not any(refused and refused[0].get("why", "\x00") in p for p in got["page"]), got["page"])
check("A. the refusal log keeps only what the page showed: the act's quiet refusal is a ledger row and no row of the log",
      not any(refused and refused[0].get("why", "\x00") in (x.get("why") or "") for x in refusals.SESSION[logged_at:]),
      refusals.SESSION[logged_at:])
reason = "nothing of the kind is here"
check("A. the first reason is told once, in the theft's brief, and nowhere in the turn's told rows again",
      told_all.count(reason) == 1 and not any(reason in (r.get("say") or "") for r in got["rows"]), (told_all.count(reason), got["rows"]))
check("A. the theft's brief holds no model-written reason", "weapons and armor" not in told_all and "weapons" not in told_all,
      told_all[:1500])

steal_ops = [o for o in getattr(ws, "line_ops", []) if o.kind == "action:steal"]
check("A. left as before f839 (review item 5): a failed theft that stood is still named as done in a line that stood in part "
      "(operation.did); its truer words are the owner's to read", steal_ops and steal_ops[-1].did, [(o.kind, o.did) for o in steal_ops])

# ---------------------------------------------------------------- B. the same line, and a ruling that needs nothing
smith2 = person("Hild Varrow", "farmer", epithet="the cooper")
scene(smith2)
got = line("I tear the steel breastplate off her rack. \"I'm taking this. Try and stop me.\"",
           [{"kind": "steal", "item": "steel breastplate", "target": smith2.id, "force": True, "summary": "steal the steel breastplate"},
            {"kind": "talk", "target": smith2.id, "force": True, "speech": "I'm taking this. Try and stop me.",
             "summary": "threaten the cooper"}],
           {"sense": "cost", "why": "a threat", "stakes": {"check": "intimidation", "hard": "fair"}, "needs": [],
            "works": "She steps back from you, wary.", "changes": []})
told_all = " ".join(got["told"])
check("B. the quoted threat needs no item and can be spoken independently of the failed theft",
      len(got["asked"]) == 1 and "attempt to speak WORKS" in told_all and not rows(got, "refused"), (got["rows"], told_all[-1200:]))
check("B. the unsupported retreat and changed attitude are never reported as facts",
      not any("She steps back from you" in s for s in [told_all, *got["page"]]), got["page"])
check("B. ...and the theft's failure still has its row", len(rows(got, "failed")) == 1, got["rows"])

# ---------------------------------------------------------------- C. a buy refused because the ware is not sold here
scene(person("Orrin Tull", "farmer"))
before = len(lying("spyglass"))
got = line("I buy a brass spyglass and sweep it along the far ridge.",
           [{"kind": "buy", "ware": "brass spyglass", "summary": "buy a brass spyglass"},
            {"kind": "other", "summary": "sweep the spyglass along the ridge"}],
           need("thing", "a brass spyglass", "a short brass glass", "from a shelf"))
ref = rows(got, "refused")
check("C. the refused buy's row keeps the ware it was after, and whose step it was",
      len(ref) == 1 and (ref[0].get("after") or {}).get("ware") == "brass spyglass" and ref[0].get("of") == ws.acting, got["rows"])
check("C. ...a buy the game refused halts the rest of the line, as before (engine/actions.py needed_by_rest): the act is never "
      "ruled and nothing is made", not got["asked"] and len(lying("spyglass")) == before and not rows(got, "made"), (got["asked"], got["rows"]))
check("C. ...and its reason is on the page once and in the told rows once",
      ref and sum(1 for p in got["page"] if ref[0]["why"] in p) == 1 and sum((r.get("say") or "").count(ref[0]["why"]) for r in got["rows"]) == 1,
      (got["page"], got["rows"]))
# the guard on that very row, as a later step that does not rest on the buy meets it (the handler run for real, in one turn)
ledger.begin()
ASKED.clear()
at = len(shown)
with ws.operation("action:other", "I buy a brass spyglass and sweep the ridge with it.") as op_c:
    buy = A(kind="buy", ware="brass spyglass", summary="buy a brass spyglass")
    ws.step = buy
    ws.on_buy(buy, "I buy a brass spyglass and sweep the ridge with it.")
    ws.halted = False
    ws.step = A(kind="other", summary="sweep the ridge with the spyglass")
    RULE[0] = need("thing", "the spyglass", "a short brass glass", "from a shelf")
    degree = act.act(ws, ws.acting, "sweep the ridge with the spyglass", "I buy a brass spyglass and sweep the ridge with it.")
    c_rows = ledger.this_turn()
    ws.step = None
c_page = [t for _, t in shown[at:]]
ledger.begin()
c_ref = [r for r in c_rows if r.get("kind") == "refused"]
check("C. an act after the refused buy is told of it and given no spyglass: refused by the refusal's road, as a lacking good is",
      op_c.state == "committed" and degree == "" and ASKED and "brass spyglass" in ASKED[-1].split(HEAD, 1)[-1] and not lying("spyglass")
      and not any(r.get("kind") == "made" for r in c_rows) and len(c_ref) == 2 and c_ref[1].get("of") == ws.acting,
      (op_c.state, degree, c_rows))
check("C. ...and the page reads one note, the buy's: the act's refusal adds none, and its reason is not the buy's",
      len(c_page) == 1 and c_ref and c_ref[0]["why"] in c_page[0] and c_ref[0]["why"] not in (c_ref[-1].get("say") or ""),
      (c_page, c_rows))

# ---------------------------------------------------------------- D. a pick_up refused: nothing of that name lies here
got = line("I scoop up the salt by the door and throw it over the threshold.",
           [{"kind": "pick_up", "item": "salt", "summary": "pick up the salt"},
            {"kind": "other", "summary": "throw the salt over the threshold"}],
           need("thing", "a handful of salt", "coarse grey salt", "from a crock by the door"))
ref = rows(got, "refused")
check("D. the refused pick_up keeps the thing it was after, and no salt is made for the act (the rest of the line halts, as before)",
      len(ref) == 1 and (ref[0].get("after") or {}).get("item") == "salt" and not lying("salt") and not rows(got, "made"), got["rows"])

# ---------------------------------------------------------------- H. a refusal that does not halt the line: a use of a thing not carried
got = line("I raise my brass spyglass and sweep the far ridge with it.",
           [{"kind": "use", "item": "brass spyglass", "summary": "use the brass spyglass"},
            {"kind": "other", "summary": "sweep the far ridge with the spyglass"}],
           need("thing", "a brass spyglass", "a short brass glass", "from a shelf"))
ref = rows(got, "refused")
told_all = " ".join(got["told"])
check("H. a refused use (which does not halt the line) keeps the thing it was after; the ruling is told of it",
      ref and (ref[0].get("after") or {}).get("item") == "brass spyglass" and got["asked"]
      and "brass spyglass" in got["asked"][0].split(HEAD, 1)[-1], (got["rows"], got["asked"][-1][-500:] if got["asked"] else ""))
check("H. ...no spyglass is made, the act is refused, and the narrator is told neither WORKS nor THE WORLD NOW HOLDS",
      not lying("spyglass") and not rows(got, "made") and len(ref) == 2 and "WORKS" not in told_all and "THE WORLD NOW HOLDS" not in told_all,
      (got["rows"], told_all[-800:]))
check("H. ...and the page reads the use's refusal once, and nothing more of the act's",
      ref and sum(1 for p in got["page"] if ref[0]["why"] in p) == 1 and not any(len(ref) > 1 and ref[1]["why"] in p for p in got["page"]),
      got["page"])

# ---------------------------------------------------------------- E. a step aimed at a person who is not here, then a ruling that needs them
here_town = pulse.town_of(ws.world, PLACE)
far = next(p for p, pl in ws.world.places.items() if pl.type in ("town", "village", "city") and pulse.town_of(ws.world, p) != here_town
           and not pl.danger)
miller = person("Garth Oaks", "miller", where=far, epithet="the miller")
scene(person("Tib Rowe", "farmer"))
people_before = {n.id for n in ws.present}
got = line("I ask the miller about the grain, and when he does not answer I shout for him to come out.",
           [{"kind": "talk", "target": miller.id, "speech": "What of the grain?", "summary": "ask the miller about the grain"},
            {"kind": "other", "summary": "shout for the miller to come out"}],
           need("person", "the miller", "a dusty man in an apron", "from the mill door", role="miller"))
check("E. through the turn, a line whose talk is aimed at someone not here is asked back whole by the audit, as before: nothing is "
      "done and no one is made", not got["rows"] and not got["asked"] and {n.id for n in ws.present} == people_before, got["rows"])
# the talk's own handler, run for real, then the act in the same turn (a talk not halted by the audit, as an intercept or a repair hands on)
ledger.begin()
ASKED.clear()
at = len(shown)
text_e = "I ask the miller about the grain, then shout for him to come out."
with ws.operation("action:talk", text_e) as op_e:
    talk = A(kind="talk", target=miller.id, speech="What of the grain?", summary="ask the miller about the grain")
    ws.step = talk
    ws.on_talk(talk, text_e)
    ws.halted = False
    ws.step = A(kind="other", summary="shout for the miller to come out")
    RULE[0] = need("person", "the miller", "a dusty man in an apron", "from the mill door", role="miller")
    act.act(ws, ws.acting, "shout for the miller to come out", text_e)
    e_rows = ledger.this_turn()
    ws.step = None
ledger.begin()
check("E. the talk to someone not here leaves its mark, with the person it was after, and no telling of its own",
      any(r.get("kind") == "failed" and (r.get("after") or {}).get("target") == miller.id and not r.get("say") for r in e_rows), e_rows)
check("E. the ruling is told of it, and no miller is made to appear for the act: it is refused",
      op_e.state == "committed" and ASKED and "the miller" in ASKED[-1].split(HEAD, 1)[-1]
      and not any(r.get("kind") == "made" for r in e_rows) and {n.id for n in ws.present} == people_before
      and any(r.get("kind") == "refused" and r.get("step") == "other" for r in e_rows),
      (op_e.state, e_rows, [n.label(ws.acting) for n in ws.present]))
e_why = [r.get("why") for r in e_rows if r.get("kind") == "refused" and r.get("step") == "other"]
check("E. ...its reason, for a person, is act.yaml's not_found: someone not found, never a thing not had",
      e_why == [EARLIER.get("not_found", "\x00").format(who="the miller")], e_why)

# ---------------------------------------------------------------- F. a steal of a real thing that fails its roll
owner = person("Wenna Pell", "farmer")
scene(owner)
with ws.operation("test", "her locket") as op_:
    o_ = store.load_npc(owner.id)
    o_.hidden = [{"name": "silver locket", "description": "a small silver locket on a chain", "worth": "ordinary", "taken": False}]
    store.save_npc(o_)
    ws.residents = [o_]
    ws.refresh_present()
real_attempt = law.attempt
law.attempt = lambda *a, **k: {"window": 24, "score": 0, "bar": 0, "mult": 1.0, "hopeless": False, "roll": 99, "degree": "failure"}
got = line("I lift her silver locket and hang it round my own neck.",
           [{"kind": "steal", "item": "silver locket", "target": owner.id, "summary": "steal the silver locket"},
            {"kind": "other", "summary": "hang the locket round my neck"}],
           need("thing", "the locket", "a silver locket", "from her neck"))
law.attempt = real_attempt
check("F. a theft that fails its roll leaves a `failed` row with what it was after",
      any(r.get("kind") == "failed" and (r.get("after") or {}).get("item") == "silver locket" for r in got["rows"]), got["rows"])
check("F. ...and the act does not make the locket", not lying("locket") and not rows(got, "made") and len(rows(got, "refused")) == 1,
      got["rows"])

# ---------------------------------------------------------------- I. a scenery pick_up of a trifle: the place supplies it (Q34)
got = line("I pick up a smooth stone and throw it at the shutter.",
           [{"kind": "pick_up", "item": "a smooth stone", "summary": "pick up a smooth stone"},
            {"kind": "other", "summary": "throw the stone at the shutter"}],
           need("thing", "a smooth stone", "a fist-sized river stone", "from the ground by the step"))
check("I. a scenery pick_up writes no `failed` row: a thing the game keeps no item of is the telling's, not a refusal",
      not rows(got, "failed") and not rows(got, "refused"), got["rows"])
check("I. ...and the act whose ruling needs the stone has it made, as before", len(lying("stone")) == 1 and len(rows(got, "made")) == 1
      and "THE WORLD NOW HOLDS" in " ".join(got["told"]), got["rows"])

# ---------------------------------------------------------------- J. two names are one thing when every word of the shorter is in the longer
same = getattr(objects, "same_thing", None)
check("J. one function says whether two names are one thing, by the game's own words (engine/objects.py same_thing)", callable(same))
if callable(same):
    check("J. ...'the breastplate' and 'breastplates' are a steel breastplate; 'steel ingot' and 'plate' are not",
          same("steel breastplate", "the breastplate") and same("steel breastplate", "breastplates")
          and not same("steel breastplate", "steel ingot") and not same("steel breastplate", "plate"))


def guarded(tried: str, wanted: str) -> tuple:
    """A step after `tried` failed, then an act whose ruling needs `wanted`: (made, refused) for this one act."""
    ledger.begin()
    with ws.operation("action:other", f"I take the {tried}, then use the {wanted}.") as op_:
        ws.failed(ws.acting, A(kind="steal", item=tried, summary=f"steal the {tried}"))
        ws.step = A(kind="other", summary=f"use the {wanted}")
        RULE[0] = need("thing", wanted, f"{wanted}, as it would be", "from a shelf")
        act.act(ws, ws.acting, f"use the {wanted}", f"I take the {tried}, then use the {wanted}.")
        rows_ = ledger.this_turn()
        ws.step = None
    ledger.begin()
    return (op_.state == "committed" and any(r.get("kind") == "made" for r in rows_),
            op_.state == "committed" and any(r.get("kind") == "refused" and r.get("step") == "other" for r in rows_))


for tried, wanted, made_ in (("steel breastplate", "the breastplate", False), ("steel breastplate", "breastplates", False),
                             ("steel breastplate", "steel ingot", True), ("steel breastplate", "plate", True),
                             ("silver ring", "the ring", False), ("silver ring", "silver candlestick", True)):
    got_ = guarded(tried, wanted)
    check(f"J. after a failed '{tried}', a need for '{wanted}' is " + ("made" if made_ else "refused"),
          got_ == ((True, False) if made_ else (False, True)), got_)

if callable(same):
    NOT_ONE = [("the miller", "the miller's boy"), ("sword", "sword belt"), ("rope", "rope ladder"), ("key", "key ring"),
               ("lamp", "lamp oil"), ("the guard", "guard captain"), ("steel breastplate", "steel")]
    NOT_ONE += [("a bottle of wine from the cellar", "cellar"), ("the key to the cellar", "cellar"), ("the head of the statue", "statue"),
                ("the side of the cart", "the cart")]
    ONE = [("steel breastplate", "the breastplate"), ("a breastplate of steel", "the breastplate"),
           ("a bottle of wine from the cellar", "wine"), ("a bottle of wine from the cellar", "a bottle of wine"),
           ("the key to the cellar", "the key"), ("a jar of oil from the cellar", "oil"), ("a pair of boots", "boots"),
           ("a suit of mail", "mail"), ("the head of the statue", "the head"), ("a jar", "a jar")]
    wrong = [(a_, b_) for a_, b_ in NOT_ONE if same(a_, b_) or same(b_, a_)] + [(a_, b_) for a_, b_ in ONE if not (same(a_, b_) and same(b_, a_))]
    check("J. the rule, both ways round: a possessor is dropped and the head word must match ('sword belt' is no sword, 'the miller's "
          "boy' no miller, 'steel' no steel breastplate), and 'a breastplate of steel' is the breastplate", not wrong, wrong)
    check("J. ...while a person's own name keeps the words alone: 'Bea' is 'Bea Lockhope'", same("Bea", "Bea Lockhope", head=False))
    check("J. ...and the joins and the measures a head is read by are data, checked at startup (objects.yaml name_joins, name_measures)",
          "to" in (objects.O.get("name_joins") or ()) and "pair" in (objects.O.get("name_measures") or ()) and objects.problems() == [],
          objects.problems())
    was_m = objects.O.get("name_measures")
    objects.O["name_measures"] = ["a pair"]
    check("J. ...a measure that is no plain word is named by the check", any("name_measures" in x for x in objects.problems()))
    objects.O["name_measures"] = was_m
    for tried, wanted, made_ in (("sword", "a sword belt", True), ("lamp", "a jar of lamp oil", True)):
        got_ = guarded(tried, wanted)
        check(f"J. after a failed '{tried}', a need for '{wanted}' is made", got_ == (True, False), got_)
    got_ = guarded("boots", "a pair of boots")
    check("J. after a failed theft of 'boots', a need for 'a pair of boots' is refused", got_ == (False, True), got_)

# (c102) Taking a filled container failed, so a ruling cannot supply that same container by its outside appearance.
for tried, wanted, expected in (("pouch of coin", "a leather pouch", (False, True)),
                                ("basket of pears", "the wicker basket", (False, True)),
                                ("flask of honey", "a flask of vinegar", (True, False)),
                                ("piece of chalk", "a chess piece", (True, False)),
                                ("silver cup of tea", "a wooden cup", (True, False))):
    got_ = guarded(tried, wanted)
    check(f"From a failed '{tried}', the ruling handles '{wanted}' by what it names", got_ == expected, got_)

# ---------------------------------------------------------------- K. a kept ruling is found by what it read, the earlier steps among them
FREE = {"sense": "yes", "why": "easy", "needs": [], "requires": [], "uses": [], "changes": [], "works": "You do it."}


def asks(text: str, fail_first: bool) -> int:
    """One act of these words in a turn of its own, after a failed step or not: how many rulings were asked for it."""
    ledger.begin()
    n0 = stub.calls.get("ActRuling", 0)
    with ws.operation("action:other", text) as op_k:
        if fail_first:
            ws.failed(ws.acting, A(kind="steal", item="pewter jug", summary="steal the pewter jug"))
        ws.step = A(kind="other", summary=text)
        RULE[0] = dict(FREE)
        act.act(ws, ws.acting, text, text)
        ws.step = None
    ledger.begin()
    assert op_k.state == "committed", op_k.state
    return stub.calls.get("ActRuling", 0) - n0


first_, second_ = asks("I rap the rafters with my knuckles", True), asks("I rap the rafters with my knuckles", False)
check("K. a ruling given after a failed step is not reused for the same words on a line with none: it is asked afresh",
      (first_, second_) == (1, 1), (first_, second_))
first_, second_ = asks("I hum to the hearth cat", False), asks("I hum to the hearth cat", True)
check("K. ...nor the other way round", (first_, second_) == (1, 1), (first_, second_))
first_, second_ = asks("I whistle a drinking song", False), asks("I whistle a drinking song", False)
check("K. ...while the same words on two lines with none reuse the kept ruling, as before", (first_, second_) == (1, 0), (first_, second_))
T = targets.targets_for(ws, ws.acting)
with ws.operation("test", "the key, bare"):
    ledger.begin()
    bare_key = act.ruled_key(ws, ws.acting, "I whistle a drinking song") if hasattr(act, "ruled_key") else None
check("K. ...and a line with none keys a ruling by its words alone, as before", bare_key == act.words_key("I whistle a drinking song"), bare_key)

# ---------------------------------------------------------------- L. the holder is not the thing sought
bea = person("Bea Marrow", "farmer")
simlib.view(bea).name_known = True
store.save_npc(bea)
scene(bea)
got = line("I reach for the brass key on her belt, then call Bea Marrow over to the window.",
           [{"kind": "steal", "item": "brass key", "target": bea.id, "summary": "steal the brass key"},
            {"kind": "other", "summary": "call Bea Marrow over to the window"}],
           need("person", "Bea Marrow", "a farmer in a muddy smock", "from beside the hearth"))
f_rows = rows(got, "failed")
check("L. a failed theft from someone here keeps the thing it was after, never its holder",
      f_rows and f_rows[0].get("after") == {"item": "brass key"}, f_rows)
check("L. ...so they can call to the holder without bringing them over",
      not any(r.get("step") == "other" for r in rows(got, "refused")) and len(got["asked"]) == 1
      and "attempt to speak WORKS" in " ".join(got["told"]) and not rows(got, "made")
      and store.load_npc(bea.id).location == PLACE and not lying("brass key"), got["rows"])

# ---------------------------------------------------------------- M. a theft with no item that chose its loot by the line's words
pell = person("Odda Pell", "farmer")
scene(pell)
with ws.operation("test", "her brooch"):
    o_ = store.load_npc(pell.id)
    o_.hidden = [{"name": "pewter brooch", "description": "a plain pewter brooch", "worth": "ordinary", "taken": False}]
    store.save_npc(o_)
    ws.residents = [o_]
    ws.refresh_present()
law.attempt = lambda *a, **k: {"window": 24, "score": 0, "bar": 0, "mult": 1.0, "hopeless": False, "roll": 99, "degree": "failure"}
got = line("I lift her pewter brooch and pin it to my own cloak.",
           [{"kind": "steal", "target": pell.id, "summary": "lift her brooch"},
            {"kind": "other", "summary": "pin the brooch to my cloak"}],
           need("thing", "the brooch", "a pewter brooch", "from her collar"))
law.attempt = real_attempt
check("M. a theft with no item that fails on the loot it chose records that loot as what it was after",
      any(r.get("kind") == "failed" and r.get("after") == {"item": "pewter brooch"} for r in got["rows"]), got["rows"])
check("M. ...so the brooch is not made for the act", not lying("brooch") and not rows(got, "made"), got["rows"])

# ---------------------------------------------------------------- N. what cannot be named as the character knows it never reaches the model
with ws.operation("test", "an unnamed target"):
    ledger.begin()
    ledger.add("failed", step="talk", what="", why="not here", after={"target": "bea_lockhope"}, of=ws.acting)
    ledger.add("refused", step="buy", what="", why="none", say="NOT DONE", after={"ware": "stock:r9:hide"}, of=ws.acting)
    req_n = act.request(ws, ws.acting, targets.targets_for(ws, ws.acting), "wave", "I wave")
    held_n = act.denied(ws, ws.acting, types.SimpleNamespace(kind="person", name="Bea Lockhope"))
    ledger.begin()
    ledger.add("failed", step="pick_up", what="pick up the lantern for bea_lockhope", why="heavy", after={"item": "lantern"}, of=ws.acting)
    req_w = act.request(ws, ws.acting, targets.targets_for(ws, ws.acting), "wave", "I wave")
    ledger.begin()
check("N. a row whose target or ware the character cannot name is left out of the request: no id reaches the model",
      HEAD not in req_n and "bea_lockhope" not in req_n and "stock:" not in req_n, req_n[-300:])
check("N. ...and the guard still has it", held_n)
check("N. a step's summary that holds an id is not given the model: its kind stands in for it",
      HEAD in req_w and "bea_lockhope" not in req_w and "pick up (lantern)" in req_w, req_w[-300:])

# ---------------------------------------------------------------- G. the other way round
got = line("I raise my brass spyglass, then wedge a loose plank under the door.",
           [{"kind": "use", "item": "brass spyglass", "summary": "use the brass spyglass"},
            {"kind": "other", "summary": "wedge a loose plank under the door"}],
           need("thing", "a loose plank", "a split board", "from the woodpile"))
check("G. a need for a DIFFERENT thing in such a line is made as before", len(lying("plank")) == 1 and len(rows(got, "made")) == 1
      and len(rows(got, "refused")) == 1 and "THE WORLD NOW HOLDS" in " ".join(got["told"]), got["rows"])

# the request on a line with no refused step: the very request it built before
T = targets.targets_for(ws, ws.acting)
with ws.operation("test", "the request, bare"):
    ledger.begin()
    bare = act.request(ws, ws.acting, T, "wave", "I wave")
    ledger.add("made", ref="object:x", name="the cup", how="ruled", say="the cup is here")       # a row of another kind: no feed
    with_other = act.request(ws, ws.acting, T, "wave", "I wave")
    ledger.add("refused", step="buy", what="buy a lamp", why="none sold", say="NOT DONE", after={"ware": "lamp"}, of="someone_else")
    with_theirs = act.request(ws, ws.acting, T, "wave", "I wave")
    ledger.add("refused", step="buy", what="buy a lamp", why="none sold", say="NOT DONE", after={"ware": "lamp"}, of=ws.acting)
    with_mine = act.request(ws, ws.acting, T, "wave", "I wave")
    ledger.begin()
check("the request with no refused or failed row is the one built before: no heading, the last passage then a blank line then the act",
      HEAD not in bare and "\n\nTHE PLAYER TRIES: wave\n" in bare, bare[-300:])
check("...a row of another kind, or another character's refusal, leaves it byte for byte the same", bare == with_other == with_theirs)
added = with_mine.replace(bare.split("\nTHE PLAYER TRIES", 1)[0], "", 1).split("\nTHE PLAYER TRIES", 1)[0]
check("...and the acting character's own refusal adds its block alone, before the act: the rest is byte for byte as it was",
      HEAD in with_mine and "lamp" in added and with_mine.replace(added, "", 1) == bare, (added, with_mine[-400:]))

# ---------------------------------------------------------------- rule 8: a second character's refused step, and the guard for them
failed_fn = getattr(ws, "failed", None)
check("one function marks a step that tried for a thing and did not get it (world.py failed)", callable(failed_fn))
if callable(failed_fn):
    other = simlib.stood_beside(ws, "second")
    scene(person("Cass Thorn", "farmer"))
    T2 = targets.targets_for(ws, "second")
    with ws.operation("action:other", "second's line") as op2:
        ledger.begin()
        ws.step = A(kind="steal", item="jade comb", summary="steal the jade comb")
        failed_fn(actor_id="second")
        theirs_req = act.request(ws, "second", T2, "comb my hair", "I comb my hair with the jade comb")
        mine_req = act.request(ws, ws.acting, targets.targets_for(ws, ws.acting), "comb my hair", "I comb my hair with the jade comb")
        RULE[0] = need("thing", "the jade comb", "a comb of green jade", "from the dresser")
        act.act(ws, "second", "comb my hair with the jade comb", "I comb my hair with the jade comb")
        theirs_rows = ledger.this_turn()
        ws.step = None
    check("rule 8: the second character's failed step is on the turn's row as theirs",
          any(r.get("kind") == "failed" and r.get("of") == "second" and (r.get("after") or {}).get("item") == "jade comb" for r in theirs_rows),
          theirs_rows)
    check("rule 8: their ruling is told of it, and the scene's own character's request is not",
          HEAD in theirs_req and "jade comb" in theirs_req.split(HEAD, 1)[-1] and HEAD not in mine_req, (theirs_req[-500:], mine_req[-300:]))
    check("rule 8: the guard holds for them: no comb made, their act refused as theirs",
          op2.state == "committed" and not lying("comb") and not any(r.get("kind") == "made" for r in theirs_rows)
          and any(r.get("kind") == "refused" and r.get("of") == "second" for r in theirs_rows), (op2.state, theirs_rows))
    with ws.operation("action:other", "the first's line") as op3:
        RULE[0] = need("thing", "the jade comb", "a comb of green jade", "from the dresser")
        ws.step = A(kind="other", summary="comb my hair")
        act.act(ws, ws.acting, "comb my hair with the jade comb", "I comb my hair with the jade comb")
        ws.step = None
    check("rule 8: ...while the scene's own character, with no refused step of their own, is given the comb as before",
          op3.state == "committed" and len(lying("comb")) == 1, (op3.state, lying("comb")))
    ledger.begin()
    del ws.player_of

# ---------------------------------------------------------------- rule 8, by a real handler: the second character acting steals
first_rec = ws.player
second_rec = simlib.copy_for_guest(first_rec, "second")
store.save_player(second_rec, second_rec.character.id)  # (c339) The direct theft operations must use the guest's row.
ws.player = second_rec
check("(rule 8: the scene's character is now the second, by id)", ws.acting == "second")
with ws.store.character_rows(second_rec.character.id) as present:
    assert present
    hold = person("Tamsin Reed", "farmer")
    scene(hold)
    text_p = "I slip the amber necklace off her neck."
    ledger.begin()
    with ws.operation("action:steal", text_p) as op_p:
        st = A(kind="steal", item="amber necklace", target=hold.id, summary="steal the amber necklace")
        ws.step = st
        ws.on_steal(st, text_p)
        ws.step = A(kind="other", summary="wear the necklace")
        RULE[0] = need("thing", "the amber necklace", "a string of amber beads", "from her neck")
        act.act(ws, ws.acting, "wear the necklace", text_p)
        ws.step = None
p_rows = ledger.this_turn()
check("rule 8 (a real handler): the second character's failed theft is on the row as theirs, and the guard refused their act as theirs",
      op_p.state == "committed" and any(r.get("kind") == "failed" and r.get("of") == "second" for r in p_rows)
      and any(r.get("kind") == "refused" and r.get("of") == "second" for r in p_rows) and not lying("necklace"), (op_p.state, p_rows))
ws.player = first_rec
with ws.operation("test", "the first character back") as op_b:
    store.save_player(first_rec)
check("(rule 8: the first character acts again)", ws.acting != "second" and op_b.state == "committed")
first_req = act.request(ws, ws.acting, targets.targets_for(ws, ws.acting), "wear the necklace", text_p)
with ws.operation("action:other", "the first's necklace") as op_f:
    ws.step = A(kind="other", summary="wear the necklace")
    RULE[0] = need("thing", "the amber necklace", "a string of amber beads", "from her neck")
    act.act(ws, ws.acting, "wear the necklace", text_p)
    ws.step = None
check("rule 8 (a real handler): ...the first character's ruling is untouched: no block in their request, their necklace made",
      HEAD not in first_req and op_f.state == "committed" and len(lying("necklace")) == 1, (first_req[-300:], op_f.state))
ledger.begin()

# ---------------------------------------------------------------- Q. the guard's quiet refusal does not halt the rest of the line
dest = "trading_square"
kettle = person("Ewan Fenn", "farmer")
scene(kettle)
got = line("I grab the copper kettle off his hook. \"Mine now.\" I walk out with it.",
           [{"kind": "steal", "item": "copper kettle", "target": kettle.id, "summary": "steal the copper kettle"},
            {"kind": "talk", "target": kettle.id, "force": True, "speech": "Mine now.", "summary": "tell him the kettle is mine now"},
            {"kind": "move", "destination": dest, "summary": "walk out"}],
           need("thing", "the copper kettle", "a dented copper kettle", "from his hook"))
check("Q. the act refused for what the theft did not get (a forced talk, whose kind halts a line when refused) halts nothing: the walk after it happens",
      len(rows(got, "refused")) == 1 and ws.player.location != PLACE, (got["rows"], ws.player.location, dest))

g.close()
print(f"\n{len(bad)} failed" if bad else "\nall passed", file=sys.__stdout__)
sys.exit(1 if bad else 0)
