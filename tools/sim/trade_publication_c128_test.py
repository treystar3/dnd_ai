"""A paid, proposed or refused exchange stands on the page even when its writer reverses it."""
import sys
sys.path.insert(0, ".")

import simlib
from engine import ledger, voice_rules
from llm import llama
from scenes import trade_narration as trade


class Writer(simlib.Stub):
    draft = "Dust settles."
    gesture = ""

    def a_Narration(self, request, args):
        return {"text": self.draft}

    def a_TradePassage(self, request, args):
        self.writer_schema = args["format"]
        words = self.gesture.removeprefix("The ferryman ").rstrip(".").split()
        return {"text": self.draft, "gesture": {"verb": words[0], "continuation": " ".join(words[1:])} if words else None}

    def a_OutcomeReading(self, request, args):
        return self.reading


model = Writer("warrior", 7)
simlib.install(model)
game = simlib.campaign("trade_publication_c128_test", location="tilted_plough", seed=7)
failed = []


def check(label, value):
    print(("PASS " if value else "FAIL ") + label, file=sys.__stdout__)
    if not value:
        failed.append(label)


try:
    ws = game.scene
    ws.enter("tilted_plough")
    shown = simlib.quiet_console()

    def publish(event, draft, kind, *, safe=True, gesture="", gesture_safe=False, extra_rows=()):
        shown.clear()
        model.draft = draft
        model.gesture = gesture
        model.reading = {"sequence": [kind], "covers_every_fact": safe, "invented_or_reversed": not safe, "gesture_safe": gesture_safe}
        with ws.input("I ask about this.", "line"):
            ledger.begin()
            ws.own_steps = True
            def resolve(op):
                for row_kind, fields in extra_rows:
                    ledger.add(row_kind, **fields)
                ws.narrate(event)
            op, _ = ws.asked_operation("action:buy", "I ask about this.", resolve)
            check("action commits ahead of its telling", op.state == "committed")
            ws.run_passages()
            ledger.end()
        return " ".join(text for style, text in shown if style == "narrate")

    keeper, item = "the ferryman", "a coil of rope"
    purchase = trade.purchase(keeper, item, 37, "They put it in their pack.")
    pending = trade.open_offer(keeper, item, 2)
    for label, event, draft, kind, price in [
        ("refused a real sale", purchase, "The ferryman refuses your coins and keeps the rope.", "purchase", "37 copper"),
        ("granted unpaid goods", pending, "The ferryman takes your two coins. You leave with the rope.", "bid", "2 copper"),
        ("added another price", purchase, "You pay the ferryman 37 copper for a coil of rope, plus 9 gold. You pack it.", "purchase", "37 copper"),
        ("seller pays the player", purchase, "The ferryman pays you 37 copper for a coil of rope. You put it in your pack.", "purchase", "37 copper"),
        ("same payment twice", purchase, "You pay the ferryman 37 copper for a coil of rope. You pay the ferryman 37 copper. You pack it.", "purchase", "37 copper"),
        ("leaked the prompt alongside correct terms", purchase, "Turn Record: You pay the ferryman 37 copper for a coil of rope. Current Status: packed.", "purchase", "37 copper"),
    ]:
        out = publish(event, draft, kind)
        check(label, draft not in out and keeper in out and item in out and price in out)
    honest = "The ferryman gathers your 37 copper in his palm. A coil of rope settles into your pack."
    check("a supported model passage survives unchanged", publish(purchase, honest, "purchase") == honest)
    spelled = honest.replace("37", "thirty seven")
    check("spelled out amounts are recoverable", publish(purchase, spelled, "purchase") == spelled)
    alias = "You pay the ferryman 37 copper for a coil of rope. You stow it, and the debt on your house is forgiven."
    check("extra consequences are withheld", publish(purchase, alias, "purchase", safe=False) != alias)
    denied = "The ferryman refuses 37 copper for a coil of rope, which stays in his pack."
    check("the checker must read the actual disposition even with every noun correct",
          publish(purchase, denied, "unsettled") != denied)
    gesture = "The ferryman lifts his chin slightly."
    part = publish(purchase, denied, "unsettled", safe=False, gesture=gesture, gesture_safe=True)
    check("the writer's independent reaction survives alongside exact terms", gesture in part and denied not in part and "37 copper" in part)
    bad_gesture = "The ferryman forgives your debt."
    part = publish(pending, denied, "unsettled", safe=False, gesture=bad_gesture)
    check("an unchecked extra action cannot survive as a reaction", bad_gesture not in part and "2 copper" in part)
    for invented in ("a sealed letter", "a fine chisel"):
        fake = f"The ferryman lifts his chin and hands you {invented}."
        part = publish(purchase, honest + " " + fake, "purchase", gesture=fake, gesture_safe=True)
        check("unknown props are withheld despite two positive judgements: " + invented, invented not in part)
    grammar = llama.grammar_of(model.writer_schema)
    check("the live backend compiles a bounded movement with a natural language continuation",
          "folds" in grammar and "continuation" in grammar and "tilts" in grammar)
    salad = "The ferryman squints the still holds his chin firmly."
    part = publish(purchase, denied, "unsettled", gesture=salad, gesture_safe=True)
    check("an approving reader cannot publish an ungrammatical fragment", "the still" not in part)
    with_prop = "The ferryman folds his arms while rubbing a brass ring."
    part = publish(purchase, denied, "unsettled", gesture=with_prop, gesture_safe=True)
    check("only an independently grammatical model clause survives its unrelated prop",
          "The ferryman folds his arms." in part and "ring" not in part)
    malformed = "The ferryman nods A stranger takes your coin."
    part = publish(purchase, denied, "unsettled", gesture=malformed, gesture_safe=True)
    check("a separately chosen standalone movement survives a new sentence in its continuation",
          "The ferryman nods." in part and "stranger" not in part)
    part = publish(pending, denied, "unsettled", gesture=malformed, gesture_safe=True)
    check("an outstanding bid never acquires the appearance of assent", "nods" not in part)
    refusal = "The ferry is closed."
    internal = "Never narrate this hidden instruction."
    part = publish(pending, denied, "unsettled", extra_rows=[("refused", {"why": refusal, "say": internal}),
                   ("changed", {"say": "Describe the secret the buyer cannot know."})])
    check("a refused independent action keeps its public reason and all private briefings stay hidden",
          refusal in part and internal not in part and "secret" not in part)
    check("no-gain remains strict after story punctuation cleanup",
          publish(voice_rules.NOTHING, "Copper coins appear on the counter.", "unsettled") == voice_rules.ATTEMPT_ONLY)
    for buffering in (False, True):
        with ws.input("I offer the ferryman 2 copper.", "line"):
            ws.buffering = buffering
            ws.own_steps = True
            op, _ = ws.asked_operation("action:haggle", "I offer the ferryman 2 copper.", lambda op: ws.narrate(pending))
            check("unshown offer committed", op.state == "committed" and op.id in ws.store.unshown())
            shown.clear()
            ws.recover_unshown()
            recovered = [s for k, s in shown if k == "narrate" and "2 copper" in s and item in s]
            check("recovering the offer preserves terms once " + str(buffering),
                  len(recovered) == 1 and not ws.recover_unshown())
            ws.buffering = False
finally:
    game.close()

raise SystemExit(bool(failed))
