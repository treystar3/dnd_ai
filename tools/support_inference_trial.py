"""Run paired support readings through ordinary input in fresh scratch campaigns (c199)."""
import argparse
import collections
import hashlib
import json
import os
from contextlib import closing, nullcontext
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

WALKER = "tala"
LIVE_TASKS = {"interpret_action", "audit_compare", "audit_plan", "ruling", "narrate", "clarify"}


class Runtime:
    def __init__(self, source=None):
        if source is None:
            from llm import llama
            source = llama.from_env()
            source.load()
        self.source = source
        self.info = source.facts()
        self.active = False
        self.calls = []
        self.stub_calls = collections.Counter()

    def route(self, stub, **kwargs):
        from llm import backend
        task = backend.current_task()
        schema = kwargs["format"].get("title")
        live = task in LIVE_TASKS or str(task).startswith("support_")
        if not self.active or not live or backend.current_lane() != "foreground":
            if self.active:
                self.stub_calls[f"{task}/{schema}"] += 1
            return stub.chat(**kwargs)
        return backend.PASS

    def chat(self, req, deadline=None):
        from llm import backend
        task = backend.current_task()
        schema = backend.title(req)
        started = time.perf_counter()
        call = {"task": task, "schema": schema, "messages": req.messages, "seed": req.sampling.seed}
        self.calls.append(call)
        try:
            reply = self.source.chat(req, deadline=deadline)
            call.update(raw=reply.text, finish=reply.finish, usage=reply.usage)
            return reply
        except Exception as error:
            call["error"] = f"{type(error).__name__}: {error}"
            raise
        finally:
            call["seconds"] = round(time.perf_counter() - started, 3)


def snapshot(game, fx, lots):
    return {"capacity": fx.capacity(game.store), "materials": {
        g: {"uid": lot.uid, "quantity": fx.material(game.scene, lot.uid)} for g, lot in lots.items()},
            "worker_location": game.store.load_player(game.scene.acting).location,
            "driver_location": game.store.load_player(fx.DRIVER).location,
            "cart": fx.cart_state(game.store)}


def travel_button(scene, destination, fx, request_id):
    pane = scene.places_data()
    choice = next(r for r in pane["local"] + pane["far"] if r["id"] == destination)
    fx.submit(scene, "#goto " + choice["id"], request_id)
    return fx.result(scene, request_id)


def run_case(game, fx, case, runtime, shown, roll):
    from engine import inventory, shared_support
    import config
    from core import paths
    from ui import console
    from ui.gui.handoff import AcceptedInput

    worker = game.scene
    worker.open_world()
    before_driver = worker.player_of(worker.acting).model_copy(deep=True)
    before_driver.character.id = fx.DRIVER
    before_driver.heard.append(fx.FAR)
    walker_row = before_driver.model_copy(deep=True)
    walker_row.character.id = WALKER
    game.store.save_player(walker_row, WALKER)
    grain = inventory.make_good("grain", 3)
    before_driver.character.inventory.append(grain)
    game.store.save_player(before_driver, fx.DRIVER)
    driver = fx.second_scene(game)
    with game.store.character_rows(fx.DRIVER):
        assert shared_support.bind_carrier(driver, fx.DRIVER, fx.CART, grain.uid, grain.quantity)
    lots = {good: inventory.make_good(good, 3) for good in shared_support.RULES["material_tags"]}
    worker.player_of(worker.acting).character.inventory.extend(lots.values())
    game.store.save_player(worker.player_of(worker.acting))
    initial = travel_button(driver, fx.FAR, fx, "approach")
    assert not initial["admitted"] and initial["heavy_lots"] == [[fx.CART, grain.uid, grain.quantity]]
    with game.store.character_rows(WALKER):
        walker = game.session.scene(game.catalog, game.store.load_player(WALKER), out=console.channel())
    initial_walker = travel_button(walker, fx.FAR, fx, "approach")
    assert not initial_walker["admitted"] and initial_walker["required"] == "light"
    worker.enter(fx.NEAR_BANK)
    game.store.save_player(worker.player_of(worker.acting))
    assert game.store.load_player(worker.acting).location == fx.NEAR_BANK
    before = snapshot(game, fx, lots)
    assert before["capacity"] == "closed" and before["driver_location"] == fx.NEAR_BANK
    shown.clear()
    runtime.calls.clear()
    runtime.stub_calls.clear()
    start_minutes = worker.minutes
    log_files = {"gateway": paths.written(config.LOG_PATH), "turn_log": paths.written(config.TURN_LOG_PATH)}
    starts = {key: path.stat().st_size if path.exists() else 0 for key, path in log_files.items()}
    started = time.perf_counter()
    forced = patch("engine.checks.roll", return_value=(roll, 1)) if roll else nullcontext()
    fx.stub.plan = [{"kind": "other", "summary": case["text"]}]
    with patch.object(worker, "handled", wraps=worker.handled) as logged, forced:
        runtime.active = True
        try:
            fx.submit(worker, case["text"], "deed")
        finally:
            runtime.active = False
    elapsed = round(time.perf_counter() - started, 3)
    audits = [{"source": c.args[0], "route": c.args[1], **c.kwargs} for c in logged.call_args_list]
    logs = {}
    for key, path in log_files.items():
        logs[key] = []
        if path.exists():
            with path.open("rb") as log:
                log.seek(starts[key])
                logs[key] = [json.loads(line) for line in log if line.strip()]
    work_page = list(shown)
    minutes = worker.minutes - start_minutes
    receipt = game.store.input_outcomes.get(worker.acting, "deed")
    facts = [v for op in receipt["operations"] for v in op["result_facts"].get("shared_support", [])]
    after = snapshot(game, fx, lots)
    worker = game.reopen(opening=False)
    reopened = snapshot(game, fx, lots)
    assert reopened == after, (reopened, after)
    assert game.store.input_outcomes.reserve(worker.acting, "deed", case["text"]) == "duplicate"
    prior = worker.minutes
    worker.play(AcceptedInput(case["text"], "deed", case["text"]))
    replay = {"minutes": worker.minutes - prior, "state": snapshot(game, fx, lots)}
    assert replay["minutes"] == 0 and replay["state"] == after, replay
    driver = fx.second_scene(game)
    shown.clear()
    successor = travel_button(driver, fx.FAR, fx, "successor")
    next_state = snapshot(game, fx, lots)
    assert successor["heavy_lots"] == [[fx.CART, grain.uid, grain.quantity]]
    assert next_state["driver_location"] == next_state["cart"][0]
    successor_page = list(shown)
    shown.clear()
    with game.store.character_rows(WALKER):
        walker = game.session.scene(game.catalog, game.store.load_player(WALKER), out=console.channel())
    unladen = travel_button(walker, fx.FAR, fx, "successor")
    return {**case, **logs, "minutes": minutes, "seconds": elapsed, "before": before, "after": after,
            "reopened": reopened, "duplicate": replay, "page": work_page, "audit": audits, "receipt": receipt,
            "facts": facts, "initial_traversal": initial, "successor": successor, "successor_state": next_state,
            "successor_page": successor_page, "initial_unladen": initial_walker, "unladen_successor": unladen,
            "unladen_location": game.store.load_player(WALKER).location, "unladen_page": list(shown), "calls": list(runtime.calls), "stub_tasks": dict(runtime.stub_calls)}


def main(source=None, argv=None):
    """A research launcher may supply a ready source with name, facts() and chat(request, deadline)."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cases", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--arm", choices=["both", "compare", "direct", "grounded", "direct-grounded"], default="both")
    name = source.name if source is not None else "llama"
    ap.add_argument("--backend", choices=[name], default=name)
    ap.add_argument("--seed", type=int, default=198)
    ap.add_argument("--roll", choices=["success", "partial", "failure"], help="fixed check for development only")
    args = ap.parse_args(argv)
    cases = json.loads(args.cases.read_text(encoding="utf-8-sig"))
    if not isinstance(cases, list) or not cases or any(not {"id", "text", "expected", "class"} <= set(c) for c in cases):
        ap.error("--cases must contain a nonempty JSON list of id, text, expected and class records")
    if len({c["id"] for c in cases}) != len(cases):
        ap.error("case IDs must be unique")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists():
        ap.error("--output must be a new report path")
    with tempfile.TemporaryDirectory(prefix="meravia-support-") as scratch:
        os.environ["MERAVIA_SAVES"] = str(Path(scratch) / "campaigns")
        os.environ["MERAVIA_LOGS"] = str(Path(scratch) / "diagnostics")
        import config
        import simlib
        from engine import roads
        from tools.sim import shared_consequence_c198_test as fx
        from ui import console

        runtime = Runtime(source)
        report = {"backend": runtime.info, "seed": args.seed, "forced_check": args.roll,
                  "input_sha256": hashlib.sha256(args.cases.read_bytes()).hexdigest(),
                  "trial_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  "live_worker_tasks": sorted(LIVE_TASKS), "other_roles": "simlib stub",
                  "road_encounter_chance": 0, "rows": []}
        args.output.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
        for name in ("npc_says", "dialogue", "status_block"):
            console.put(name, lambda *a, _name=name, **k: fx.SHOWN.append(
                (_name, str(a[2]) if _name == "status_block" else " ".join(str(v) for v in a))))
        with patch.object(config, "SHARED_CONSEQUENCES", True), patch.dict(roads.R, chance_per_leg=0):
            for i, case in enumerate(cases):
                pair = ("direct", "grounded" if args.arm == "direct-grounded" else "compare")
                arms = pair if i % 2 == 0 else tuple(reversed(pair))
                for arm in arms if args.arm in {"both", "direct-grounded"} else [args.arm]:
                    fx.stub = simlib.Stub("warrior", args.seed)
                    with simlib.stand_in(chat=lambda **kwargs: runtime.route(fx.stub, **kwargs), below=runtime), \
                            patch.object(config, "SUPPORT_READING", arm), \
                            closing(simlib.campaign(f"support_trial_{i}_{arm}", seed=args.seed, location=fx.NEAR)) as game:
                        row = run_case(game, fx, case, runtime, fx.SHOWN, args.roll)
                    row["arm"] = arm
                    report["rows"].append(row)
                    tmp = args.output.with_name(args.output.name + ".partial")
                    tmp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
                    tmp.replace(args.output)
                    print(f"{case['id']} {arm}: {len(row['calls'])} live calls, {row['seconds']}s", flush=True)


if __name__ == "__main__":
    main()
