"""(c159) The ordinary reader, its shaped variants and the turn agree on the first fifteen deeds."""
import json
import sys
from pathlib import Path
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib

stub = simlib.Stub("warrior", 159)
simlib.install(stub)
shown = simlib.quiet_console()
import config
from engine import candidates, ledger, refusals
from llm import gateway, runtime
from llm.contracts import ActionPlan
from scenes import agreement_reader as agreements, investigation
from tools import replay

bad = []


def check(label, ok, value=""):
    print(("ok   " if ok else "FAIL ") + label, "" if ok else value)
    if not ok:
        bad.append(label)


targets = "wheel spokes axle rim hub linchpin yoke shafts traces buckle chain brake seat canopy lantern hinge latch".split()


def look(target):
    return {"kind": "look", "item": target, "summary": f"inspect the {target}"}


steps = [look(t) for t in targets]
clauses = [f"I inspect the {t}." for t in targets]
sourced = [dict(s, purpose="ordinary", source=c) for s, c in zip(steps, clauses)]
scene = agreements.ReadingScene("traveler", "yard", 1, "", (), (), ())
sources = {"wheelwright": investigation.Source("keeper", "Wheelwright", "A worn wheel", 5, False, ())}
for base, records in ((ActionPlan, steps), (agreements.schema_for(scene), sourced)):
    for schema in (base, investigation.contract(base, sources)):
        has_evidence = "evidence" in schema.model_fields
        read = schema.model_validate({"actions": records, **({"evidence": []} if has_evidence else {})})
        check(f"{base.__name__} evidence={has_evidence} keeps 15 in order and retains each later deed",
              [s.item for s in read.actions] == targets[:15] and [s.item for s in read.dropped] == targets[15:])
        if base is not ActionPlan:
            check("verbatim agreement grounding includes the withheld clauses and prepares only the allowed deeds",
                  [s.item for s in agreements.prepare(scene, " ".join(clauses), read)] == targets[:15])

same = {"kind": "talk", "speech": "Good morning."}
crowd = ActionPlan.model_validate({"actions": [*steps[:14], same, same, *steps[14:]]})
check("ordinary group speech counts once before applying the cap",
      len(crowd.actions) == 15 and crowd.actions[-1].kind == "talk" and [s.item for s in crowd.dropped] == targets[14:])
two_people = [dict(same, source="Good morning.", purpose="ordinary", target=who) for who in ("ada", "ben")]
separate = agreements.AgreementPlan.model_validate({"actions": [*sourced[:13], *two_people, *sourced[13:]]})
check("the agreement reader counts distinct addresses separately",
      [s.target for s in separate.actions[-2:]] == ["ada", "ben"] and [s.item for s in separate.dropped] == targets[13:])
unpunctuated = [dict(s, source=s["source"].rstrip(".")) for s in sourced]
whole_input = " ".join(s["source"] for s in unpunctuated)
grounded = agreements.AgreementPlan.model_validate({"actions": unpunctuated}, context={"player_line": whole_input})
check("a fully grounded agreement plan can locate its execution boundary without punctuation",
      grounded.kept_input == " ".join(s["source"] for s in unpunctuated[:15]))

ws = simlib.campaign("action_limit_c159", location="trading_square", seed=159).scene
ws.enter("trading_square")
config.TURN_LOG_PATH = str(simlib.saves_path("action_limit_c159", "turns.jsonl"))
config.AUDIT_ENABLED = True
config.LODGING_AGREEMENTS = False
ceilings = []
stub.a_ActionPlan = lambda u, k: ceilings.append(k["options"]["num_predict"]) or {"actions": steps}
compare = []
stub.a_AuditMeaning = lambda u, k: {"meaning": "Inspect each named part of the cart."}
stub.a_AuditVerdict = lambda u, k: compare.append(u) or {"matches": True, "reason": "They inspect the parts in order."}
ran, briefs = [], []


def inspect(intent, text):
    ran.append(intent.item)
    ws.narrate(intent.summary, text)


ws.on_look = inspect
ws._narrate_now = lambda event, player_text="": briefs.append((event, ledger.untold()))
line = " ".join(clauses)
ws.turn(line)
rows = [json.loads(r) for r in Path(config.TURN_LOG_PATH).read_text(encoding="utf-8").splitlines()]
row = next(r for r in rows if r.get("text") == line and r.get("handled_by") == "interpret")
ops = [op for op in ws.store.load_operations()["ops"] if op["kind"] == "action:look"]
omissions = [s["summary"] for s in steps[15:]]
check("fifteen distinct actions reach their own committed operations in order", ran == targets[:15] and len(ops) == 15, ran)
check("the audit sees which clauses the engine has deferred under the limit",
      compare and all(s in compare[0].split("PLAN:")[-1] for s in omissions))
check("the turn log preserves each overflow step beside the raw reading",
      [s["item"] for s in row["interpreter"][0].get("dropped", [])] == targets[15:])
check("a promoted replay carries the same omissions into its audit",
      replay.promote_case(row).get("withheld") == omissions)
check("the live wire has room for a sourced plan with overflow within the runtime limit",
      ceilings == [candidates.I["plan_answer_tokens"]]
      and len(json.dumps({"actions": sourced, "evidence": []})) < ceilings[0] <= runtime.largest_answer(), ceilings)
check("an interpreter that runs out of tokens retries structured JSON without dropping deeds",
      "JSON" in gateway.cut_off_reason("interpret_action", ActionPlan, ceilings[0]))
check("the narrator receives the omissions with the first fifteen committed observations",
      any(all(s in " ".join(facts) for s in omissions) and steps[14]["summary"] in event for event, facts in briefs))
check("the page and refusal record name exactly the remaining two actions in order",
      any(f'{candidates.I["actions_per_line"]} things at a time. Left undone: ' + "; ".join(omissions) + "." in s for _, s in shown)
      and any(r["kind"] == "undone" and r["why"].endswith("; ".join(omissions)) for r in refusals.SESSION))

stub.a_AuditVerdict = lambda u, k: {"matches": False, "reason": "Check the order of the cart parts."}
for second, expected in ((steps[:15], omissions), (steps[:1], [])):
    reads = iter((steps, second))
    stub.a_ActionPlan = lambda u, k: {"actions": next(reads)}
    seen_before = len(shown)
    ws.turn(line)
    notes = [s for _, s in shown[seen_before:] if "Left undone:" in s]
    check(f"only the adopted reading determines overflow after a {len(second)}-step rereading",
          len(notes) == bool(expected) and all(word in notes[0] for word in expected), notes)

waits = []
real_wait = ws.on_wait


def wait(intent, text):
    before = ws.minutes
    real_wait(intent, text)
    waits.append((ws.minutes - before, text))


ws.on_wait = wait
config.AUDIT_ENABLED = False
tail = "I wait until seven in the evening."
timed = [{"kind": "wait", "wait_minutes": 2, "summary": "wait two minutes"}, *steps[:14],
         {"kind": "wait", "wait_until": "evening", "summary": tail}]
stub.a_ActionPlan = lambda u, k: {"actions": timed}
ws.turn(" ".join(["I wait two minutes.", *clauses[:14], tail]))
check("the real wait advances only two minutes and never receives the excluded deadline",
      waits and waits[-1][0] == 2 and "evening" not in waits[-1][1], waits)
check("a verbatim withheld sentence has just one final stop in its notice",
      any(f"Left undone: {tail} Say them again" in s for _, s in shown))
requests = []
stub.a_ActionPlan = lambda u, k: requests.append(u) or {"actions": [{"kind": "look"}]}
ws.turn("What happened to the last thing I asked for?")
check("the next reading sees the published notice that the sixteenth deed was left undone",
      requests and f"Left undone: {tail}" in requests[0].split("PLAYER TYPED:")[0])
try:
    ActionPlan.model_validate({"actions": timed}, context={"player_line": line + " I wait until seven in the evening only if she asks."})
    rejected = False
except ValidationError:
    rejected = True
check("a model cannot exclude a fragment and leave the player's qualifier unaccounted for", rejected)
print(f"\n{len(bad)} failed")
sys.exit(bool(bad))
