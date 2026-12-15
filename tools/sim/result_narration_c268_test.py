"""(c268) A receipt, a rejected draft and a fact still owed to the actor have distinct lifetimes."""
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
import simlib
from core.interrupts import Interrupt
from engine import failures, ledger, operation, outcome_prose, purse, voice_rules
from scenes import trade_narration
from ui import console

RECEIPT = "Seven copper received."
FACT = "The cord seller paid the player seven copper for the reel."
DENIED = "You kept the brass ring."
DRAFT = "You hand the brass ring to the keeper."
FALSE_COMPLETION = "The awning is finished in a single breath."
TWO = [{"kind": "look"}, {"kind": "wait"}]


def check(description, condition):
    assert condition, description
    print("ok  ", description)


class Narrator(simlib.Stub):
    def __init__(self):
        super().__init__("warrior", 7)
        self.mode = "accept"
        self.requests = []

    def a_Narration(self, text, request):
        self.requests.append(text)
        if self.mode == "offline":
            raise ConnectionError("the fixture narrator is offline")
        if self.mode == "contradict":
            return {"text": DRAFT}
        if self.mode == "false_completion":
            return {"text": FALSE_COMPLETION}
        return super().a_Narration(text, request)


def fallbacks(ws):
    ledger.begin()
    # Start with the saved row shape so the readers are exercised independently of its writer.
    seen = ledger.add("gained", {"what": "copper spool"}, of=ws.acting, shown="Spool collected.", say="A spool was collected.")
    check("a shown success stands alone after narration fails", ws.stood_standin(ws.rng) == [] and not seen.get("told"))
    ws.line_failed = [object()]
    check("a failed step adds no duplicate line for the shown success", ws.line_standin(ws.rng) == [] and not seen.get("told"))
    ws.line_failed = []
    new = ledger.add("gained", {"what": "reed whistle"}, of=ws.acting)
    lines = ws.stood_standin(ws.rng)
    check("a different unshown success still gets one stand-in", len(lines) == 1 and "reed whistle" in lines[0]
          and new.get("told") and not seen.get("told"))
    ledger.begin()
    check("a rowless operation keeps its plain stand-in", ws.stood_standin(ws.rng)[0] in failures.F["stood_any"])
    trade = trade_narration.ActionOutcome("Terms settled.", public="Terms settled.")
    extra = {"kind": "gained", "facts": {"what": "button"}}
    text = trade_narration.receipt_with_rows(trade, [seen, extra], ws.rng)
    check("a purchase fallback only adds another outcome if its receipt still needs to be shown",
          "button" in text and "spool" not in text.lower() and extra.get("told") and not seen.get("told"))
    refusal = {"kind": "refused", "why": "the shutter stayed closed", "shown": "The shutter stayed closed.",
               "say": "The player could not open the shutter.", "carry": True, "of": ws.acting}
    text = trade_narration.receipt_with_rows(trade, [refusal], ws.rng)
    check("a trade fallback does not repeat another action's shown refusal or spend its narrator fact",
          text == trade.public and not refusal.get("told"))
    offer = trade_narration.ActionOutcome("Purchase settled.", public="Purchase settled.", kind="purchase",
                                         seller="Mara", item="cord", amounts=(7,), stock_ids=("cord_id",))
    paid = {"kind": "paid", "amount": 7, "say": "The player paid Mara for the cord.", "shown": RECEIPT}
    ordinary = {"kind": "gained", "item": "cord_id"}
    trade_narration.receipt_with_rows(offer, [paid, ordinary], ws.rng)
    check("a trade receipt covers legacy stock rows but cannot discharge an explicit B2 narrator fact",
          ordinary.get("told") and not paid.get("told"))
    with ws.operation("test", "Inspect the facts") as op:
        shown = ledger.add("gained", {"what": "spool"}, of=ws.acting, shown="Spool collected.", passage_only=True)
        operation.transfer(ws.acting, "in", "spool", shown)
        loose = ledger.add("gained", {"what": "awl"}, of=ws.acting, passage_only=True)
        carried = ledger.add("gained", {"what": "clasp"}, of=ws.acting)
        operation.transfer(ws.acting, "in", "clasp", carried)
        sale = ledger.add("received", {"amount": "seven copper", "who": "the weaver"}, of=ws.acting,
                          why="sale", amount=7, say=FACT)
        ledger.add("failed", of=ws.acting, step="give", after={"item": "brass ring"})
        observation = outcome_prose.read(ws, ws.acting, ws.store.load_place(ws.player_of(ws.acting).location))
        ledger.told()
        rejected = ws.show_conflict(observation, DRAFT)
    check("a shown row gets no fallback from either the passage-only rows or the transfer record",
          op.state == "committed" and [r["facts"].get("what") for r in observation.untold] == ["awl", "clasp", None]
          and observation.untold[0] is loose)
    check("the specific fallback for an unrelated payment settles that row and leaves the receipt untold",
          rejected and sale in observation.untold and sale.get("told") and not shown.get("told"))
    ledger.end()


def pay_for_reel(ws):
    """Only this fixture opts the existing purse writer into B2; the purse still makes the real payment."""
    from engine.results import result
    add = ledger.add

    def declare(kind, facts, **fields):
        with patch.object(ledger, "add", add):
            return result(kind, facts, line=RECEIPT, **fields)

    owner = ws.player_of(ws.acting)
    with patch.object(ledger, "add", declare):
        purse.move(owner.character, 7, "sale", say=FACT, facts={"what": "the reel", "amount": "seven copper"})
    ws.store.save_player(owner)


def play_outcome(mode, paid):
    stub = Narrator()
    simlib.install(stub)
    page = simlib.quiet_console()
    game = simlib.campaign(f"receipt_{mode}_{int(paid)}_c268", seed=7, location="trading_square")
    try:
        ws = game.scene
        ws.enter("trading_square")
        simlib.notes_seen(ws)
        start = ws.player_of(ws.acting).character.coins
        other = simlib.stood_beside(ws, "kellan")
        game.store.save_player(other, "kellan")

        def first(intent, text):
            if paid:
                pay_for_reel(ws)
            ws.narrate("The player examines the counter.")

        def second(intent, text):
            ledger.add("failed", of=ws.acting, step="give", after={"item": "brass ring"})
            console.note(DENIED)
            event = "The player leaves the ring where it was."
            ws.narrate(event + " " + voice_rules.NOTHING if mode == "false_completion" else event)

        ws.on_look, ws.on_wait = first, second
        stub.plan, stub.mode = TWO, mode
        page.clear()
        ws.play("I look around and wait.")
        texts = [text for kind, text in page]
        check(f"{mode}, paid={paid}: the refusal reaches the page and the false transfer draft stays off it",
              DENIED in texts and DRAFT not in texts and FALSE_COMPLETION not in texts and bool(stub.requests))
        check(f"{mode}, paid={paid}: the page shows the correct number of receipts",
              texts.count(RECEIPT) == int(paid))
        if mode in ("contradict", "false_completion"):
            check(f"the rejected draft gives the all-failed line only for the all-failed control (paid={paid})",
                  (voice_rules.ATTEMPT_ONLY in texts) == (not paid))
        rows = [r for op in ws.store.load_operations()["ops"] for r in op["rows"]]
        check("the save records the refused transfer and each actual payment exactly once",
              sum(r.get("shown") == RECEIPT for r in rows) == int(paid)
              and any(r.get("kind") == "failed" and r.get("after", {}).get("item") == "brass ring" for r in rows))
        ws = game.reopen(opening=False)
        owner = game.store.load_player()
        other = game.store.load_player("kellan")
        check("reopening preserves both purses and keeps narrator facts with the right character",
              owner.character.coins == start + 7 * int(paid) and other.character.coins == start and not other.carried
              and [item["say"] for item in owner.carried] == ([FACT] if paid and mode != "accept" else []))
        if paid:
            check("the narrator was offered the receipt's fact in the original request", any(FACT in text for text in stub.requests))
        stub.mode, stub.plan = "accept", [{"kind": "look"}]
        page.clear()
        for wanted in (int(paid and mode != "accept"), 0):
            stub.requests.clear()
            ws.play("I look around the square.")
            earlier = [line for request in stub.requests for line in request.splitlines() if line.startswith("EARLIER, ALREADY SETTLED")]
            check("only the first eligible narration after reopening is offered a still-owed sale",
                  sum(line.count(FACT) for line in earlier) == wanted and not game.store.load_player().carried)
        check("later telling never repeats the mechanical receipt", ("ledger", RECEIPT) not in page)
    finally:
        game.close()


def interrupted_carry(kind, mode, owed, *, prepared=""):
    stub = Narrator()
    simlib.install(stub)
    page = simlib.quiet_console()
    game = simlib.campaign(f"interrupted_{kind.replace(':', '_')}_{mode}_c268", seed=7, location="trading_square")
    try:
        ws = game.scene
        ws.enter("trading_square")
        simlib.notes_seen(ws)
        start = ws.player_of(ws.acting).character.coins

        def first(intent, text):
            pay_for_reel(ws)
            if prepared == "opening":
                ws.opening_telling("The party sights the gatekeeper.", None)
            elif prepared == "place":
                request = ws.place_passage_request("The player studies the counter.", text, "")
                check("the discarded place request really contains the sale", FACT in request)
            ws.narrate("The player examines the counter.")

        def second(intent, text):
            ledger.add("failed", of=ws.acting, step="give", after={"item": "brass ring"})
            ws.narrate("The ring stays where it was.")

        ws.on_look, ws.on_wait = first, second
        stub.plan, stub.mode = TWO, mode
        game.crash_after_commit(kind)
        try:
            ws.play("I look around and wait.")
        except Interrupt:
            pass
        else:
            raise AssertionError(f"did not stop at {kind}")
        ws = game.reopen(opening=False)
        page.clear()
        ws.recover_unshown()
        if kind == "action:look":
            check("the unopened receipt appears once on recovery", page.count(("ledger", RECEIPT)) == 1)
        check(f"{kind}/{mode}: a restart retains exactly the sale fact the narrator still owes",
              [r["say"] for r in game.store.load_player().carried] == ([FACT] if owed else []))
        check("recovery does not repeat the payment", game.store.load_player().character.coins == start + 7)
        stub.mode, stub.plan = "accept", [{"kind": "look"}]
        for expect in (int(owed), 0):
            stub.requests.clear()
            ws.play("I look around the square.")
            earlier = [line for request in stub.requests for line in request.splitlines() if line.startswith("EARLIER, ALREADY SETTLED")]
            check("the recovered fact reaches only its first eligible passage", sum(s.count(FACT) for s in earlier) == expect)
    finally:
        game.close()


def carried_audience():
    from engine.results import result
    stub = Narrator()
    simlib.install(stub)
    simlib.quiet_console()
    game = simlib.campaign("carried_audience_c268", seed=7, location="trading_square")
    try:
        ws = game.scene
        ws.enter("trading_square")
        simlib.notes_seen(ws)
        named = ["npc:mara"]

        def inspect(intent, text):
            for label, audience in (("brass", []), ("linen", named), ("twine", None)):
                fields = {"visible_to": audience} if audience is not None else {}
                result("found", {"what": label}, of=ws.acting, line=label, say=label, carry=True, **fields)
            check("an empty audience excludes every NPC on the original turn",
                  ledger.decided("npc:mara") == ["linen", "twine"] and ledger.decided("npc:edda") == ["twine"])

        ws.on_look = inspect
        stub.plan = [{"kind": "look"}]
        game.crash_after_commit("action:look")
        try:
            ws.play("I inspect the counter.")
        except Interrupt:
            pass
        else:
            raise AssertionError("missed the inspection commit")
        ws = game.reopen(opening=False)
        check("a reopened receipt keeps an empty, named or public audience exactly as declared",
              [(say, seen) for _, say, seen in ws.earlier_lines(ws.acting)] == [("brass", []), ("linen", named), ("twine", None)])
    finally:
        game.close()


def carried_on_journey(destinations, owed, *, interrupt):
    stub = Narrator()
    simlib.install(stub)
    simlib.quiet_console()
    game = simlib.campaign("receipt_journey_c268", seed=7, minutes=1500, location="parth")
    try:
        ws = game.scene
        ws.enter("parth")
        simlib.notes_seen(ws)
        older = "The potter offered the player a jar in Parth."
        owner = ws.player_of(ws.acting)
        owner.carried = [{"id": "potter:0", "say": older, "town": "parth", "receipt": True}]
        game.store.save_player(owner)
        ws.on_look = lambda intent, text: pay_for_reel(ws)
        stub.plan = [{"kind": "look"}] + [{"kind": "move", "destination": place} for place in destinations]
        stub.mode = "offline"
        if interrupt:
            game.crash_after_commit("action:move")
        try:
            ws.play("I check the counter and walk on.")
        except Interrupt:
            assert interrupt
        else:
            assert not interrupt, "missed the movement commit"
        ws = game.reopen(opening=False)
        owner = game.store.load_player()
        check("the real movement handler reached the destination", owner.location == destinations[-1])
        check("receipts remain in their town of origin and a later return does not recreate them",
              [(e["say"], e["town"]) for e in owner.carried] == ([(older, "parth"), (FACT, "parth")] if owed else []))
        ws.recover_unshown()
        stub.plan, stub.mode = [{"kind": "look"}], "accept"
        stub.requests.clear()
        ws.play("I look around.")
        earlier = [line for req in stub.requests for line in req.splitlines() if line.startswith("EARLIER, ALREADY SETTLED")]
        check("only a walk within the same town leaves the two facts for the next narrator",
              all(sum(line.count(say) for line in earlier) == int(owed) for say in (older, FACT)))
    finally:
        game.close()


def bounded_carry():
    stub = Narrator()
    simlib.install(stub)
    simlib.quiet_console()
    game = simlib.campaign("bounded_receipt_c268", seed=7, location="trading_square")
    try:
        ws = game.scene
        ws.enter("trading_square")
        simlib.notes_seen(ws)
        owner = ws.player_of(ws.acting)
        prior = [f"Earlier delivery number {i}." for i in range(int(purse.P["carried_kept"]))]
        owner.carried = [{"id": f"delivery:{i}", "town": "parth", "say": say} for i, say in enumerate(prior)]
        game.store.save_player(owner)

        def sell(intent, text):
            pay_for_reel(ws)
            ws.narrate("The player returns to the counter.")

        ws.on_look = sell
        stub.plan, stub.mode = [{"kind": "look"}], "offline"
        ws.play("I look around the square.")
        earlier = [line for req in stub.requests for line in req.splitlines() if line.startswith("EARLIER, ALREADY SETTLED")]
        check("the current passage still sees every earlier fact it began with and the new sale only as a current fact",
              earlier and all(FACT not in line and all(s in line for s in prior) for line in earlier)
              and any(req.count(FACT) == 1 for req in stub.requests))
        ws = game.reopen(opening=False)
        saved = game.store.load_player().carried
        check("the durable receipt respects the existing cap, ordering and sale amount",
              [r["say"] for r in saved] == prior[1:] + [FACT] and saved[-1].get("receipt") is True
              and saved[-1]["coin"] == {"why": "sale", "amount": 7})
        stub.mode = "accept"
        game.crash_after_commit("passage")
        stub.requests.clear()
        try:
            ws.play("I look around the square.")
        except Interrupt:
            pass
        else:
            raise AssertionError("missed the later passage commit")
        check("the later passage that committed really received the sale fact", any(FACT in req for req in stub.requests))
        ws = game.reopen(opening=False)
        ws.recover_unshown()
        check("interrupting after its accepted telling cannot resurrect the earlier B2 fact",
              FACT not in [r["say"] for r in game.store.load_player().carried])
    finally:
        game.close()


stub = Narrator()
simlib.install(stub)
simlib.quiet_console()
game = simlib.campaign("receipt_fallback_c268", seed=4, location="trading_square")
try:
    fallbacks(game.scene)
finally:
    game.close()
for mode, paid in (("contradict", False), ("contradict", True), ("offline", True), ("accept", True),
                   ("false_completion", False), ("false_completion", True)):
    play_outcome(mode, paid)
for stop, mode, owed in (("action:look", "accept", True), ("passage", "contradict", True), ("passage", "accept", False),
                         ("tail", "offline", True), ("tail", "accept", False)):
    interrupted_carry(stop, mode, owed)
for prepared in ("opening", "place"):
    interrupted_carry("action:look", "accept", True, prepared=prepared)
carried_audience()
carried_on_journey(["greywood"], False, interrupt=True)
carried_on_journey(["trading_square"], True, interrupt=True)
carried_on_journey(["greywood", "parth"], False, interrupt=False)
bounded_carry()
print("ALL PASS")
