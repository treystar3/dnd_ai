"""The audit compares a purchase with the actual seller's listing, including its service or goods."""
import sys
sys.path.insert(0, ".")

import config
import simlib
from engine import intent_audit
from llm.contracts import ActionIntent
from scenes import agreement_reader


stub = simlib.Stub("warrior", 8)
simlib.install(stub)
simlib.quiet_console()
requests, failures = [], []
stub.a_AuditMeaning = lambda *_: {"meaning": "The guest wants to pay the stated seller."}
stub.a_AuditVerdict = lambda req, _: requests.append(req) or {"matches": True, "reason": "An ordinary purchase."}


def check(label, ok):
    print(("PASS " if ok else "FAIL ") + label, file=sys.__stdout__)
    if not ok:
        failures.append(label)


game = simlib.campaign("audit_ware_c156_test", seed=8, location="tilted_plough", minutes=660)
try:
    ws = game.scene
    ws.enter("tilted_plough")
    host = next(n for n in ws.present if n.role == "innkeeper")
    cook = next(n for n in ws.present if n.role == "cook")
    config.LODGING_AGREEMENTS = True
    ws.haggle_factor = 0.8
    for seller, kind, detail in ((host, "room", "lodging service"), (cook, "meal", "served meal"),
                                 (host, "item", "physical goods")):
        ware = next(w for w in ws.wares_of(seller) if w.kind == kind)
        price = ws.quote_ware(seller, ware).price
        line = f"I pay for {ware.name}."
        step = ActionIntent(kind="buy", target=seller.id, ware=ware.id)
        requests.clear()
        result = intent_audit.audit(line, [step], ws.situation(), ws.audit_asker())
        brief = requests[0].partition("PLAN:\n")[2].partition("\nTHINGS TO WATCH")[0] if requests else ""
        check(kind + " reaches the real comparison with its seller, type, name and current unit price",
              price != ware.price and result.described == brief and detail in brief
              and ware.name in brief and seller.label(ws.acting) in brief and f"{price} copper" in brief)
        step._source_clause = line
        requests.clear()
        agreement_reader.check_transfers(ws, "What time is checkout? " + line, [step])
        check(kind + " has the same listing when compared as one clause of a mixed request",
              bool(brief and requests and brief in requests[0] and detail in requests[0]))
    wrong = ActionIntent(kind="buy", target=cook.id, ware="room")
    check("a named seller who has no such ware supplies no other person's terms",
          "lodging service" not in intent_audit.describe([wrong], ws.situation()))
    config.LODGING_AGREEMENTS = False
    check("the control has the same plan description as an audit without local listing facts",
          intent_audit.describe([step], ws.situation())
          == intent_audit.describe([step], intent_audit.Situation(present=ws.situation().present)))
finally:
    game.close()

sys.exit(bool(failures))
