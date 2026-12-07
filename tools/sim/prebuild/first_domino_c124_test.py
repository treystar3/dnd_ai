"""(c124) First Domino before implementation (pillars 1 and 6). Run this file as a plain script.

The stub supplies intent and the direct act of collapsing the support. A prepared data-only card
bypasses creation. No fixture supplies a forecast, a secondary physical effect or a cooldown.
"""
import os
import re
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

GIFT_ID = "set-sorcerer-clockwork-sorcery.04"
SITE = "trading_square"
bad = []


def check(label, passed, detail=""):
    print(("PASS " if passed else "FAIL ") + label + (f" | {detail}" if detail else ""))
    if not passed:
        bad.append(label)


def run():
    import simlib
    from core.models import Ability, KeyItem
    from engine import features, field, loadout, locks, streams, targets
    from storage import statehash

    stub = simlib.Stub("mage", 38)
    simlib.install(stub)
    simlib.quiet_console()
    game = simlib.campaign("first_domino_c124", cls="mage", seed=38, location=SITE)
    try:
        scene = game.scene
        scene.enter(SITE)
        char = scene.player_of(scene.acting).character
        north = locks.make("the millrace gate", "", "ordinary", [])
        south = locks.make("the granary gate", "", "ordinary", [north])
        place = game.store.load_place(SITE)
        place.locks.extend([north, south])
        game.store.save_place(place)
        char.key_items.append(KeyItem(id="mill_key", name="iron key", opens=north["id"]))
        gift = Ability(id=GIFT_ID, name="First Domino", description="See what would move, open, snap or fall.",
                       effect="utility", tier="light", reach="extended", resource="mana", context="out_of_combat",
                       cost=0, cooldown=0, tags=["prediction", "mechanism", "insight"])
        char.actives.append(gift)
        check("the proposed card is prepared as a test fixture", gift in loadout.prepared(char))
        game.store.save_player(scene.player_of(scene.acting))

        def gates():
            return {lock["id"]: lock["state"] for lock in game.store.load_place(SITE).locks}

        def key_ids():
            return [(key.id, key.opens) for key in game.store.load_player().character.key_items]

        with scene.operation("test", "set up a raised gate supported by a pole"):
            kind = features.kinds_here(game.world.places[SITE])[0]

            def part(name, what, links=()):
                return features.register(scene, SITE, name, kind, what, "known", "authored",
                                         links=list(links), extra={"holds": "none"})

            pole = part("the mill support", "The single upright pole bears the full weight of the raised portcullis.")
            portcullis = part("the raised portcullis", "Held up only by the mill support.", [pole.ref])
            yard = part("the yard barrier", "Freestanding on its own posts.")
        game.close()
        shutil.copytree(simlib.saves_path("first_domino_c124"), simlib.saves_path("first_domino_support_c124"))
        game = simlib.campaign("first_domino_c124", fresh=False)
        scene = game.scene
        check("reload keeps the key linked to one of two closed gates",
              (char.key_items[-1].id, north["id"]) in key_ids()
              and gates()[north["id"]] == gates()[south["id"]] == "locked")
        check("reload keeps the supported gate, its described support and a separate barrier",
              pole.ref in game.store.load_entity(portcullis.ref).data["links"]
              and pole.ref not in game.store.load_entity(yard.ref).data["links"]
              and "full weight" in game.store.load_entity(pole.ref).data["what"])

        def forecast(words, subject, verb, control, setup):
            observed = []
            normal_apply = scene.field_apply

            def snapshot():
                durable = statehash.dump(game.store)
                actor = scene.player_of(scene.acting).model_dump(mode="json")
                # (c124) The real cast may record its own deadline while the imagined action runs.
                actor.get("field", {}).get("cd", {}).pop(GIFT_ID, None)
                if actor.get("field", {}).get("cd") == {}:
                    actor["field"].pop("cd")
                return durable, scene.minutes, streams.snapshot(), actor

            def watch(ability, intent, text):
                before = snapshot()
                result = normal_apply(ability, intent, text)
                after = snapshot()
                observed.append((ability.field_use, result, before, after))
                return result

            stub.plan = [{"kind": "ability", "ability": GIFT_ID}]
            turn_start = scene.minutes
            with patch.object(scene, "field_apply", watch):
                scene.turn(words)
            route, result, first, last = observed[-1] if observed else ("not reached", None, None, None)
            raw = str(result or "").strip()
            print(f"OBSERVED {setup} field route: {route} | outcome: {raw or '(none)'}")
            if first:
                print(f"OBSERVED whole turn: {scene.minutes-turn_start} minutes; field resolution: {last[1] - first[1]} elapsed minutes, "
                      f"game dice consumed={first[2] != last[2]}")

            def predicts(noun):
                subject_phrase = r"\b(?:the )?" + re.escape(noun) + r"\s+(?:(?:would|will)\s+)?"
                claim = re.compile(subject_phrase + verb + r"\b", flags=re.I)
                clauses = re.split(r"[.!?;]|\bbut\b", raw.lower())
                hedged = r"\b(?:not|never|no|might|maybe|perhaps|uncertain|unsure|unlikely|whether|if)\b"
                return any(claim.search(clause) and not re.search(hedged, clause) for clause in clauses)

            # (c124) Read the field result directly so a narrator cannot invent the consequence.
            claimed = predicts(subject) and not predicts(control)
            check(f"{setup} forecast identifies the affected object and consequence", claimed)
            if claimed:
                check(f"{setup} imagined action leaves the stored campaign and acting character intact",
                      first[0] == last[0] and first[3] == last[3])
                check(f"{setup} hypothetical action leaves the clock and game dice untouched", first[1:3] == last[1:3])
                return first[1]
            print("BLOCKED forecast purity and recharge acceptance: no engine forecast to compare.")
            return None

        closed = gates()
        keys_before = key_ids()
        cast_at = forecast("I use First Domino on my key. What would opening its matching lock do?",
                           "millrace gate", r"(?:open(?:s)?|unlock(?:s)?|swing(?:s)? open)",
                           "granary gate", "key")
        check("asking leaves the real gates and the carried key unchanged", gates() == closed and key_ids() == keys_before)
        scene = game.reopen(opening=False)
        check("both gates are still locked on reopening", gates() == closed)
        if cast_at is not None:
            saved_gift = next(ab for ab in scene.player_of(scene.acting).character.actives if ab.id == GIFT_ID)
            check("the saved field deadline allows the next forecast at minute 30",
                  field.ready_in(scene.fld, saved_gift, cast_at + 29) == 1
                  and field.ready_in(scene.fld, saved_gift, cast_at + 30) == 0)
        start = scene.minutes
        stub.plan = [{"kind": "unlock", "item": "the millrace gate"}]
        scene.turn("I unlock the millrace gate with my iron key.")
        minutes_spent = scene.minutes - start
        scene = game.reopen(opening=False)
        check("actual key use opens only its own gate and preserves the key through another reload",
              gates()[north["id"]] == "open" and gates()[south["id"]] == "locked" and key_ids() == keys_before,
              f"{gates()}, elapsed minutes={minutes_spent}")
        if cast_at is not None:
            check("the observed forecast agrees with the real outcome", gates()[north["id"]] == "open")

        game.close()
        game = simlib.campaign("first_domino_support_c124", fresh=False)
        scene = game.scene

        def collapsed(ref):
            return "collapsed" in features.now_of(game.store.load_entity(ref), scene.minutes)

        check("the independent support trial starts before any use",
              not scene.fld.get("cd", {}).get(GIFT_ID) and not any(collapsed(ref) for ref in (pole.ref, portcullis.ref, yard.ref)))
        forecast_at = forecast("I use First Domino on the mill support. What would happen if I knocked it down?",
                               "raised portcullis", r"(?:fall(?:s)?|drop(?:s)?|collapse(?:s)?|slam(?:s)? down)",
                               "yard barrier", "support")
        scene = game.reopen(opening=False)
        check("asking about the support leaves all three structures standing after reload",
              not any(collapsed(ref) for ref in (pole.ref, portcullis.ref, yard.ref)))
        table = targets.targets_for(scene, scene.acting)
        direct = next(row.code for row in table.rows if row.ref == pole.ref)
        # (c124) Supply the direct act only. Predicting a fall in the fixture would hide absent world physics.
        stub.plan = [{"kind": "other"}]
        stub.act_ruling = {"sense": "yes", "changes": [{"target": direct, "becomes": "state", "state": "collapsed"}]}
        scene.turn("I knock the mill support down.")
        scene = game.reopen(opening=False)
        check("actually knocking the support down persists its collapse", collapsed(pole.ref))
        check("the independently supported yard barrier stays upright", not collapsed(yard.ref))
        check("the portcullis falls when its sole support is removed", collapsed(portcullis.ref))
        if forecast_at is not None:
            check("forecast and actual support removal agree after reopening", collapsed(portcullis.ref) and not collapsed(yard.ref))
    finally:
        game.close()


if __name__ == "__main__":
    with TemporaryDirectory(prefix="meravia_domino_") as scratch:
        os.environ["MERAVIA_SAVES"] = str(Path(scratch, "campaigns"))
        os.environ["MERAVIA_LOGS"] = str(Path(scratch, "logs"))
        run()
    sys.exit(bool(bad))

