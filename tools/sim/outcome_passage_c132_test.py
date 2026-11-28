"""An action's public outcome reaches the committed passage without spending a place observation."""
import sys
sys.path.insert(0, ".")

import simlib
from engine import ledger, money, operation
from scenes import trade_narration


class Reader(simlib.Stub):
    def a_Narration(self, request, args):
        self.requests.append((operation.current().kind if operation.current() else "", request))
        return super().a_Narration(request, args)


reader = Reader("warrior", 7)
reader.requests = []
simlib.install(reader)
game = simlib.campaign("outcome_passage_c132_test", seed=7, location="tilted_plough")
failed = []


def check(label, passed):
    print(("PASS " if passed else "FAIL ") + label, file=sys.__stdout__)
    if not passed:
        failed.append(label)


try:
    ws = game.scene
    ws.enter("tilted_plough")
    simlib.quiet_console()
    raw = "I ask the keeper to throw in a horse."
    arrival = "The ferry returned while you were away."
    ws._arrival_lines = [arrival]
    ws.__dict__.pop("_shown_here", None)
    observed = []
    ws.adopt_from_passage = observed.append
    with ws.input(raw, "line"):
        ledger.begin()
        event = trade_narration.purchase("the keeper", "a room", 57, "The room is theirs until morning.")
        def reserve(op):
            ledger.add("gained", facts={"what": "a key"}, say="The keeper has handed over a key.")
            ws.narrate(event, raw)
        op, _ = ws.asked_operation("action:buy", raw, reserve)
        check("no writer runs inside the purchase", op.state == "committed" and not reader.requests)
        ws.run_passages()
        kind, req = reader.requests[-1]
        check("committed writer receives terms and the independent ledger row",
              kind == "passage" and event in req and "handed over a key" in req and not ledger.untold())
        check("request contains only the authenticated account of the action",
              raw not in req and arrival not in req and "VISIBLE:" not in req and "RECENT NARRATION:" not in req)
        check("action leaves place information for its own observation",
              ws.__dict__.get("_arrival_lines") == [arrival] and not ws.__dict__.get("_shown_here", {}).get("place"))
        check("published action is remembered and checked for named places",
              observed == ws.recent_narration[-1:])
        ledger.end()

    bid = trade_narration.open_offer("the hostler", "a saddle", 1_000_000)
    check("an unaffordable offer claims only an unchanged purse",
          money.words(1_000_000) in bid and "purse is unchanged" in bid)
    ws.buffering = True
    ws.narrate(bid, raw)
    ws.narrate(event, raw)
    ws.buffering = False
    ws.flush(raw)
    _, req = reader.requests[-1]
    check("coalesced outcomes keep their order and focus",
          req.index(bid) < req.index(event) and "VISIBLE:" not in req and raw not in req)

    ws.narrate(str(event), raw)
    _, req = reader.requests[-1]
    check("identical unmarked words use the ordinary writer and consume the visit",
          raw in req and arrival in req and "VISIBLE:" in req and "_arrival_lines" not in ws.__dict__
          and ws.__dict__.get("_shown_here", {}).get("place"))
finally:
    game.close()

raise SystemExit(bool(failed))
