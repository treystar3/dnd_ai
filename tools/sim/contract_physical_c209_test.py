"""(c209) Ordinary objects and doors can support a later, actor-owned observation."""
import json
import re
import sys
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import config
import simlib
from engine import actor, features, objects, physical_placement, ruling
from llm.contracts import Ruling
from ui import console


def seat(game, name, spot=""):
    sheet = game.store.load_player().model_copy(deep=True)
    sheet.character.id, sheet.character.name, sheet.spot = name, name.capitalize(), spot
    game.store.save_player(sheet, name)
    return game.session.scene(game.catalog, sheet, out=console.channel())


def perform(ws, terms, *, abort=False, false_displacement=""):
    from scenes import contract_physical as rules
    from storage import material_writes
    with ws.store.character_rows(ws.acting), actor.bind(ws.actor), ws.input("physical", "physical"):
        with ws.operation("test", "physical") as op:
            with material_writes.observe(ws.store, True) as writes:
                out = rules.apply(ws, terms, occurrence=2)
                if false_displacement:
                    displaced, = [fact for fact in out["facts"] if fact["kind"] == "Displaced"]
                    displaced["relation"] = false_displacement
                rules.verify_writes(ws, terms, out, writes)
                if abort:
                    raise ValueError("interrupt a native motion")
    assert op.state == ("rolled_back" if abort or false_displacement else "committed"), op.failure
    return out


def main():
    with patch.object(config, "ACTION_CONTRACT_PILOT", True), simlib.install(simlib.Stub("warrior", 112)), closing(
            simlib.campaign("contract_physical_c209", seed=112, location="tilted_plough")) as game:
        simlib.quiet_console()
        ws = game.scene
        ws.enter("tilted_plough")
        doors = [e for e in features.here(game.store, "tilted_plough") if features.operable(e)]
        assert doors, "ordinary interior entry supplies no native operable support"
        door = doors[0]
        assert door.data["operable"]["position"] == "closed"
        assert not game.store.load_entity(physical_placement.REGISTRY)
        assert not objects.here(game.store, "tilted_plough"), "the world planted a solution object with the closure"
        with ws.operation("test", "native ruling"):
            need = dict(kind="thing", name="a folded tally", what="creased at one corner")
            ruled = Ruling.model_validate(dict(sense="yes", answer="", needs=[need]),
                    context={"capabilities":list(ruling.C), "becomes":list(features.F["becomes"])})
            for _ in range(2):
                ruling.make_room(ws, ws.acting, ruled)
        first, second = objects.here(game.store, "tilted_plough")
        assert first.name == second.name and first.data["incarnation"] != second.data["incarnation"]
        from scenes import contract_physical as rules
        assert {first.ref, second.ref, door.ref} <= {r["id"] for r in rules.public_subjects(ws, ws.acting).values()}
        out_of_reach = seat(game, "visitor", spot="feature:tilted_plough:attic")
        assert door.ref not in {r["id"] for r in rules.public_subjects(out_of_reach, "visitor").values()}
        occurrence = dict(id=0, actor=ws.acting, method="", activity="position", roles=dict(item=first.ref, support=door.ref),
                          incarnations=dict(item=first.data["incarnation"], support=door.data["incarnation"]), relation="",
                          setting="", desired_effect="FallsOnOpening", delegated=["relation"], problem="")
        assert not rules.compile(ws, ws.acting, occurrence, discovery=False)
        terms, = rules.compile(ws, ws.acting, occurrence)
        assert terms["method"] == "Place" and terms["relation"] == "pinched" and terms["derivation"]
        assert not rules.compile(ws, ws.acting, {**occurrence, "delegated":[]})
        assert not rules.compile(ws, ws.acting, {**occurrence, "incarnations":{"item":0, "support":1}})
        assert perform(ws, rules.prepare(ws, ws.acting, "Take", item=first.ref))["status"] == "committed"
        assert perform(ws, terms)["status"] == "stale"
        rebound = rules.rebind(ws, terms, occurrence)
        assert rebound and rebound["versions"] != terms["versions"]
        assert (rebound | {"versions":terms["versions"]}) == terms
        assert rules.rebind(ws, {**terms,"rule_version":2}, occurrence) is None
        assert rules.rebind(ws, {**terms,"derivation":[]}, occurrence) is None
        assert rules.rebind(ws, terms, {**occurrence,"roles":{"item":second.ref,"support":door.ref}}) is None
        assert rules.rebind(ws, terms, {**occurrence,"desired_effect":"TravelsOnOpening"}) is None
        assert rules.rebind(ws, {**terms, "label":"Different terms"}, occurrence) is None
        terms = rebound
        assert perform(ws, terms)["facts"][0]["kind"] == "Placed"
        fixed = rules.prepare(ws, ws.acting, "Place", item=second.ref, site=door.ref, relation="fixed")
        assert perform(ws, fixed)["facts"][0]["relation"] == "fixed"
        mover = seat(game, "lin")
        opened = rules.prepare(mover, "lin", "MoveClosure", site=door.ref, setting="open")
        perform(mover, opened, abort=True)
        assert game.store.load_entity(door.ref).data["operable"]["position"] == "closed"
        opened_result = perform(mover, opened)
        fell, = [f for f in opened_result["facts"] if f["kind"] == "Displaced"]
        assert (fell["item"], fell["item_incarnation"], fell["relation"]) == (first.ref, first.data["incarnation"], "floor")
        assert perform(mover, opened)["status"] != "committed"
        with patch.object(config, "ACTION_CONTRACT_PILOT", False):
            game.reopen(False)
        viewer = seat(game, "coral")
        inspect = rules.prepare(viewer, "coral", "Inspect", site=door.ref)
        seen = perform(viewer, inspect)["facts"]
        assert {(f["viewer"],f["item"],f["item_incarnation"],f["relation"],f["site"],f["site_incarnation"]) for f in seen} == {
            ("coral", o.ref, o.data["incarnation"], relation, door.ref, door.data["incarnation"])
            for o, relation in [(first,"floor"), (second,"fixed")]}
        assert all(f["kind"] == "Observed" and f["minute"] == viewer.minutes and f["occurrence"] == 2 for f in seen)
        assert all("lin" not in str(f) for f in seen)
        assert perform(viewer, rules.prepare(viewer, "coral", "MoveClosure", site=door.ref, setting="closed"))["status"] == "committed"
        travels, = rules.compile(viewer, "coral", {**occurrence, "actor":"coral", "desired_effect":"TravelsOnOpening"})
        assert travels["relation"] == "moving"
        perform(viewer, travels)
        moved = perform(viewer, rules.prepare(viewer, "coral", "MoveClosure", site=door.ref, setting="open"))
        assert [f["relation"] for f in moved["facts"] if f["kind"] == "Displaced"] == ["moving"]
        closed = perform(viewer, rules.prepare(viewer, "coral", "MoveClosure", site=door.ref, setting="closed"))
        assert [f["relation"] for f in closed["facts"] if f["kind"] == "Displaced"] == ["moving"]
        pending = rules.prepare(viewer, "coral", "Inspect", site=door.ref, item=first.ref)
        objects.change(game.store, game.store.load_entity(first.ref), "hidden", viewer.minutes)
        assert pending and perform(viewer, pending)["status"] == "stale"
        only_site = rules.prepare(viewer, "coral", "Inspect", site=door.ref)
        assert [f["item"] for f in perform(viewer, only_site)["facts"]] == [second.ref]
        assert first.ref not in {r["id"] for r in rules.public_subjects(viewer, "coral").values()}
        objects.change(game.store, game.store.load_entity(first.ref), "gone", viewer.minutes)
        replacement = objects.make(game.store, "tilted_plough", first.name, minute=viewer.minutes)
        assert replacement.ref == first.ref and replacement.data["incarnation"] != first.data["incarnation"]
        assert perform(viewer, pending)["status"] == "stale"
        unplaced = rules.prepare(viewer, "coral", "Inspect", site=door.ref, item=replacement.ref)
        seen_elsewhere = perform(viewer, unplaced)
        assert seen_elsewhere["status"] == "committed" and not seen_elsewhere["facts"]
        objects.change(game.store, replacement, "broken", viewer.minutes)
        assert rules.prepare(viewer, "coral", "Place", site=door.ref, item=replacement.ref, relation="fixed") is None
        broken = perform(viewer, rules.prepare(viewer, "coral", "Inspect", item=replacement.ref))
        assert broken["facts"][0]["state"] == "broken" and "broken" in broken["text"]
        # (c209) A new native contact law drives the exact public capability, actual motion and row projection.
        carried_by_motion = next(law for law in physical_placement.MOTION_RULES if law.after == "moving")
        variant = replace(carried_by_motion, before="fixed", effect="CarriesFromRim", version=9)
        with patch.object(physical_placement, "MOTION_RULES", (variant,)):
            with patch.object(rules, "PUBLIC_EFFECTS", physical_placement.opening_cards()), patch.object(
                    rules, "REGISTRY", rules.Registry(rules.placement_rules())):
                distinct = dict(occurrence, actor="coral", roles=dict(item=second.ref, support=door.ref),
                                incarnations=dict(item=second.data["incarnation"], support=door.data["incarnation"]),
                                desired_effect=variant.effect)
                derived, = rules.compile(viewer, "coral", distinct)
                assert derived["relation"] == "fixed" and variant.effect in rules.PUBLIC_EFFECTS
                assert any(link["rule_id"] == variant.effect and link["version"] == 9 for link in derived["derivation"])
                opening = rules.prepare(viewer, "coral", "MoveClosure", site=door.ref, setting="open")
                perform(viewer, opening, false_displacement="floor")
                assert game.store.load_entity(second.ref).data["physical_item"]["relation"] == "fixed"
                changed = perform(viewer, opening)
                transitions = [(f["item"], f["relation"]) for f in changed["facts"] if f["kind"] == "Displaced"]
                assert transitions == [(second.ref, "moving")]
        print("Ordinary births, exact physical placement, two conditional mechanics, scoped inspection, rollback and reopen verified.")


def parts(text, entries, start=0):
    copied = []
    for role, phrase, *value in entries:
        at = text.index(phrase, start)
        start = at + len(phrase)
        copied.append(dict(role=role, text=phrase, start=at, end=start, value=value[0] if value else ""))
    return copied


def reading(method, evidence, **fields):
    return dict(activity="", scope="now", audience="ordinary", grouping="ordered", **{"method":method, "parts":evidence}) | fields


class ColdReader(simlib.Stub):
    """Captured semantic proposals use only aliases actually shown to this seat."""
    def a_ContractReading(self, message, options):
        view = json.loads(message)
        text = view["declaration"]
        self.reads.append(text)
        rows = view["subjects"]
        item = next(((alias,r["label"]) for alias,r in rows.items() if r["kind"] == "item"), ("",""))
        site = next(((alias,r["label"]) for alias,r in rows.items() if "MoveClosure" in r["methods"]), ("",""))
        who = next(((alias,r["label"]) for alias,r in view["people"].items() if r["label"] == "Dara"), ("",""))
        if text.startswith("I take "):
            picks = [reading("Take", parts(text, [("actor","I"), ("method","take"), ("item",item[1],item[0])]))]
        elif text == "I go to the Tilted Plough.":
            dest = next(alias for alias,label in view["places"].items() if label == "the Tilted Plough")
            return {"alternatives":[{"legacy":[dict(kind="move", destination=dest, source=text)]}]}
        elif text.startswith("I position "):
            tail = f"so when {site[1]} opens {item[1]} falls to the floor"
            evidence = parts(text, [("actor","I"), ("method","position"), ("item",item[1],item[0]),
                     ("join","at"), ("support",site[1],site[0]), ("delegated","wherever works","relation"),
                     ("effect",tail,"FallsOnOpening")])
            basis = parts(text, [("link","so when"), ("support",site[1],site[0]), ("event","opens","OpenTransition"),
                       ("subject",item[1],item[0]), ("result","falls to the floor","FallsToFloor")], evidence[-1]["start"])
            picks = [reading("", evidence, activity="position", effect_basis=basis)]
        elif text.startswith("Open "):
            picks = [reading("MoveClosure", parts(text, [("method","Open","open"), ("support",site[1],site[0])]))]
        elif text.startswith("I place "):
            picks = [reading("Place", parts(text, [("actor","I"), ("method","place"), ("item",item[1],item[0]),
                              ("relation","in the gap of","pinched"), ("support",site[1],site[0])]))]
        elif text.startswith("If I see "):
            subject, place = item[1], site[1]
            guarded = parts(text, [("guard","If I see"), ("guard_item",subject,item[0]), ("guard_relation","on the floor","floor"),
                           ("method","tell"), ("target",who[1],who[0]), ("words","It is lying there.")])
            inspect = parts(text, [("order","after"), ("actor","I"), ("method","inspect"), ("site",place,site[0]),
                            ("join","for"), ("item",subject,item[0])], text.index("after"))
            picks = [reading("Speak", guarded, scope="conditional", needs=1), reading("Inspect", inspect)]
        else:
            raise AssertionError(text)
        return {"alternatives":[{"occurrences":picks}]}


def submit(ws, key, words):
    from ui.gui.handoff import AcceptedInput
    assert ws.store.input_outcomes.reserve(ws.acting, key, words) == "accepted"
    ws.play(AcceptedInput(words, key, words))
    assert not ws.last_crash, (key, ws.last_failure)
    return ws.store.input_outcomes.get(ws.acting, key)


def play_chosen(ws, key, words):
    from storage import action_programs
    receipt = submit(ws, key, words)
    question = ws.store.load_question(ws.acting)
    assert question, (words, receipt)
    pick, = re.findall(r"Choose [1-9][0-9]* from list [1-9][0-9]*", question["question"])
    decided = submit(ws, key + "_pick", pick)
    steps = action_programs.steps(ws.store, ws.acting, key)
    assert steps, (key, decided)
    return steps


class Screen(console.Channel):
    def __init__(self):
        self.text = ""

    def write(self, text, end="\n"):
        self.text += text + end


def four_seats(discovery=True):
    from scenes import contract_physical as rules
    from storage import action_programs, contract_pages
    stub = ColdReader("warrior", 112)
    stub.reads = []
    with patch.object(config, "ACTION_CONTRACT_PILOT", True), patch.object(config, "ACTION_CONTRACT_DISCOVERY", discovery), simlib.install(stub), closing(
            simlib.campaign(f"contract_physical_c209_seats_{discovery}", seed=112, location="trading_square", minutes=150)) as game:
        simlib.quiet_console()
        ws = game.scene
        ws.opening()
        subjects = rules.public_subjects(ws, ws.acting)
        prop, = [r for r in subjects.values() if r["kind"] == "item"]
        assert any(prop["label"].casefold() in line.casefold() for line in ws.lying_here())
        assert not any("MoveClosure" in r["methods"] for r in subjects.values())
        step, = play_chosen(ws, "take", f"I take {prop['label']}.")
        assert step["status"] == "committed" and game.store.load_entity(prop["id"]).owner == ws.acting, step
        features.ensure(ws, "trading_square")
        assert not objects.here(game.store, "trading_square"), "returning to a workshop duplicated its offcut"
        submit(ws, "walk", "I go to the Tilted Plough.")
        assert ws.player_of(ws.acting).location == "tilted_plough"
        assert not objects.here(game.store, "tilted_plough")
        door, = [r for r in rules.public_subjects(ws, ws.acting).values() if "MoveClosure" in r["methods"]]
        name, surface = prop["label"], door["label"]
        assert game.store.load_entity(door["id"]).data["operable"]["position"] == "closed"
        declaration = f"I position {name} at {surface} wherever works so when {surface} opens {name} falls to the floor."
        if not discovery:
            unresolved = submit(ws, "delegated", declaration)
            assert not ws.store.load_question(ws.acting)
            assert any(op["result_facts"]["action_contract"]["status"] == "unresolved" for op in unresolved["operations"]
                       if "action_contract" in op["result_facts"])
            assert game.store.load_entity(prop["id"]).owner == ws.acting
            declaration = f"I place {name} in the gap of {surface}."
        step, = play_chosen(ws, "rig", declaration)
        assert step["status"] == "committed" and step["terms"]["relation"] == "pinched", step
        assert bool(step["terms"]["derivation"]) == discovery
        lin, coral, dara = [seat(game, name) for name in ("lin","coral","dara")]
        question = f'If I see {name} on the floor, tell Dara "It is lying there." after I inspect {surface} for {name}.'
        refused = play_chosen(coral, "guard_false", question)
        assert [r["status"] for r in refused] == ["committed","condition_unmet"], refused
        assert not contract_pages.pending(game.store, "dara")
        moved, = play_chosen(lin, "opened", f"Open {surface}.")
        fallen, = [f for f in moved["evidence"]["facts"] if f["kind"] == "Displaced"]
        assert fallen["item"] == prop["id"] and fallen["item_incarnation"] == prop["incarnation"]
        with patch.object(config, "ACTION_CONTRACT_PILOT", False):
            game.reopen(False)
        coral = game.session.scene(game.catalog, game.store.load_player("coral"), out=console.channel())
        inspected, said = play_chosen(coral, "guard_true", question)
        seen, = inspected["evidence"]["facts"]
        assert (seen["kind"], seen["viewer"], seen["item"], seen["site"], seen["relation"]) == (
            "Observed","coral",prop["id"],door["id"],"floor")
        assert "lin" not in seen.values() and ws.acting not in (seen["actor"], seen["viewer"])
        heard, = [f for f in said["evidence"]["facts"] if f["kind"] == "Heard" and f["observer"] == "dara"]
        assert heard["speaker"] == "coral" and heard["words"] == "It is lying there."
        page = contract_pages.pending(game.store,"dara")
        assert len(page) == 1 and "It is lying there." in str(page) and "pinched" not in str(page)
        assert contract_pages.pending(game.store, "lin") == page and contract_pages.pending(game.store, ws.acting) == page
        assert not contract_pages.pending(game.store, "coral")
        dara = game.session.scene(game.catalog, game.store.load_player("dara"), out=Screen())
        with actor.bind(dara.actor):
            assert dara.recover_unshown() and not dara.recover_unshown()
        assert "It is lying there." in dara.actor.out.text and "pinched" not in dara.actor.out.text
        assert "Lin" not in dara.actor.out.text and door["id"] not in dara.actor.out.text
        assert contract_pages.pending(game.store, "lin") == page and not contract_pages.pending(game.store, "dara")
        assert action_programs.steps(game.store,"dara","opened") == []
        assert len(stub.reads) == (6 if discovery else 7) and not any(line.startswith("Choose ") for line in stub.reads)
        print(f"Four-seat normal inputs: {len(stub.reads)} declarations, 5 accepted choices, discovery={discovery}.")
        if discovery:
            submit(coral, "race", question)
            offered = game.store.load_question("coral")["question"]
            selection, = re.findall(r"Choose [1-9][0-9]* from list [1-9][0-9]*", offered)
            lin = game.session.scene(game.catalog, game.store.load_player("lin"), out=console.channel())
            play_chosen(lin, "take_again", f"I take {name}.")
            submit(coral, "race_pick", selection)
            results = action_programs.steps(game.store, "coral", "race")
            assert [r["status"] for r in results] == ["stale", "condition_unmet"], results
            assert not results[0]["evidence"]["facts"] and not contract_pages.pending(game.store, "dara")
            assert game.store.load_entity(prop["id"]).owner == "lin"


if __name__ == "__main__":
    main()
    four_seats()
    four_seats(False)
