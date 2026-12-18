"""Evaluate ordinary four-seat play from the same saved fixture in both declaration arms.

main(source=None, argv=None) accepts a connected source with name, facts() and chat(req, deadline).
--cases takes a JSON list (or {"cases": [...]}) of {id, setup?, turns, seats?, objects?}.
Each turn has {id, seat, text} (including ordinary # commands) or a pane action in "pane".
Optional reopen_before, duplicate_of, and when_pending exercise continuations and redelivery.
Seat overrides map player, nera, corin and ivo to name, place, kit and omit_materials.
Optional objects are {ref, name, place}. Each turn may carry checks, e.g.
[{"path": "/after/folios/object:parth:dispatch_folio/indicator", "equals": "intact"}].
Checks inspect only the resulting diagnostic trace. They never enter a model request.
--answers injects raw reader replies as {case_id: {turn_id: {"graph": {...}, "direct": {...}}}}.
--reader-prompt replaces a single arm's system instructions from a file; the production
schema, authorization checks, owner catalog and consumer paths still run. --profile labels a run.
"""
import argparse
from contextlib import ExitStack, closing, contextmanager
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SEATS = {"player": ("Mira", "parth"), "nera": ("Nera", "parth"),
         "corin": ("Corin", "parth"), "ivo": ("Ivo", "willowmead")}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, record):
    tmp = path.with_suffix(path.suffix + ".partial")
    tmp.write_text(json.dumps(record, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    tmp.replace(path)


def make_screens():
    from ui import console

    class Screen(console.Channel):
        def __init__(self):
            self.shown = []
            self.surface = "text"

        @contextmanager
        def kind(self, name):
            previous, self.surface = self.surface, name
            try:
                yield
            finally:
                self.surface = previous

        def write(self, text, end="\n"):
            self.shown.append((time.perf_counter(), self.surface, text + end))

        def panel(self, name, data):
            self.shown.append((time.perf_counter(), "panel", {"name": name, "data": data}))
            return True

        def ask(self, main=False, menu=False):
            raise RuntimeError("this turn requested an unprovided interactive input")

    return {seat: Screen() for seat in SEATS}


class Recorder:
    def __init__(self, source, stub):
        from llm import backend
        self.source = source
        self.stub = backend.StandIn(chat=stub.chat, name="stub")
        self.active = False
        self.calls = []
        self.answer = None

    def chat(self, req, deadline=None):
        from engine import actor
        from llm import backend
        from tools.support_inference_trial import LIVE_TASKS
        if not self.active:
            return self.stub.chat(req, deadline)
        task, schema = backend.current_task(), backend.title(req)
        reader = schema in {"GraphAnswer", "DirectAnswer"}
        route = "live" if self.source and backend.current_lane() == "foreground" and task in LIVE_TASKS else "stub"
        if reader and self.answer is not None:
            route = "injected"
        start = time.perf_counter()
        call = dict(actor=actor.who(), task=task, schema=schema, backend=route, messages=req.messages,
                    max_tokens=req.max_tokens, seed=req.sampling.seed, request=backend.neutral_request(req))
        self.calls.append(call)
        try:
            if route == "injected":
                reply = backend.Reply(json.dumps(self.answer, ensure_ascii=False))
            else:
                reply = (self.source if route == "live" else self.stub).chat(req, deadline=deadline)
            call.update(raw=reply.text, finish=reply.finish, usage=reply.usage)
            return reply
        except Exception as error:
            call["error"] = f"{type(error).__name__}: {error}"
            raise
        finally:
            call["seconds"] = round(time.perf_counter() - start, 4)


def scene_for(game, who, screens):
    store = game.store
    with store.character_rows(who) as exists:
        if not exists:
            raise ValueError(f"unknown trial seat {who}")
        return game.session.scene(game.catalog, store.load_player(), out=screens[who])


def prepare_fixture(game, case, screens):
    import simlib
    from engine import folio_seal
    from ui import console
    store = game.store
    seat_overrides = case.get("seats", {})
    if set(seat_overrides) - set(SEATS):
        raise ValueError("fixture names an unknown seat")
    base = store.load_player()
    for who, (name, place) in SEATS.items():
        spec = seat_overrides.get(who, {})
        player = base.model_copy(deep=True) if who == base.character.id else simlib.copy_for_guest(base, who)
        player.character.name = spec.get("name", name)
        player.location = spec.get("place", place)
        if player.location not in game.world.places:
            raise ValueError(f"unknown trial location {player.location}")
        store.save_player(player, who)
    primary = scene_for(game, "player", screens)
    with console.use(screens["player"]):
        primary.open_world()
    for obj in case.get("objects", []):
        folio_seal.enroll(store, obj.get("place", "parth"), ref=obj["ref"], name=obj["name"])
    for who in SEATS:
        ws = scene_for(game, who, screens)
        spec = seat_overrides.get(who, {})
        if spec.get("kit", who == "player"):
            folio_seal.stock(ws, who)
        omit = set(spec.get("omit_materials", []))
        if not spec.get("kit", who == "player"):
            omit.update(("wax", "hair"))
        if omit - {"wax", "hair"}:
            raise ValueError("unknown material omission")
        if omit:
            excluded = {row["uid"] for row in folio_seal.materials(ws, who) if row["role"] in omit}
            player = ws.player_of(who)
            player.character.inventory = [lot for lot in player.character.inventory if lot.uid not in excluded]
            store.save_player(player, who)


def snapshot(store):
    folios = {thing.ref: {"name": thing.name, "place": thing.place, "custody": thing.state, "owner": thing.owner,
                          **thing.data["closure"]} for thing in store.find_entities(kind="object") if "closure" in thing.data}
    ferries = {f.ref: {"position": f.state, **f.data} for f in store.find_entities(kind="ferry")}
    orders = {o.owner: {"state": o.state, "deadline": o.deadline, **o.data} for o in store.find_entities(kind="ferry_order")}
    seats = {}
    for who in SEATS:
        p = store.load_player(who)
        kit = store.load_entity(f"folio_kit:{who}")
        uids = {lot.uid for lot in p.character.inventory}
        seats[who] = {"name": p.character.name, "place": p.location, "spot": p.spot, "coins": p.character.coins,
                      "pack": [{"uid": i.uid, "name": i.name, "quantity": i.quantity} for i in p.character.inventory],
                      "starter_materials": {role: int(uid in uids) for role, uid in (kit.data["lots"] if kit else {}).items()},
                      "question": store.load_question(who)}
    return {"minutes": store.meta.minutes, "folios": folios, "ferries": ferries, "orders": orders, "seats": seats}


def check(trace, criterion):
    path = criterion["path"]
    value = trace
    try:
        for word in path.removeprefix("/").split("/"):
            key = word.replace("~1", "/").replace("~0", "~")
            value = value[int(key)] if isinstance(value, list) else value[key]
    except (KeyError, IndexError, TypeError, ValueError):
        return dict(path=path, passed=False, reason="path_absent")
    if "equals" in criterion:
        passed = type(value) is type(criterion["equals"]) and value == criterion["equals"]
    elif "excludes" in criterion or "contains" in criterion:
        mode = "contains" if "contains" in criterion else "excludes"
        found = criterion[mode].casefold() in json.dumps(value, ensure_ascii=False).casefold()
        passed = found == (mode == "contains")
    else:
        raise ValueError("a check must specify equals, contains or excludes")
    return {**criterion, "passed": passed}


def turn(game, ws, screens, recorder, spec, past, answer, phase):
    from ui.gui.handoff import AcceptedInput, AcceptedPaneAction
    who, tid = ws.acting, spec["id"]
    other = spec.get("duplicate_of")
    request = other or tid
    if other:
        if (who, other) not in past:
            raise ValueError(f"{tid} replays a request this seat never made")
        payload = past[who, other]
    else:
        payload = spec["text"] if "text" in spec else spec["pane"]
    if spec.get("when_pending") and not game.store.load_question(who):
        return {"id": tid, "seat": who, "phase": phase, "skipped": "no_pending_choice"}
    before = snapshot(game.store)
    for screen in screens.values():
        screen.shown.clear()
    recorder.calls.clear()
    recorder.answer = answer
    started = time.perf_counter()
    admission = game.store.input_outcomes.reserve(who, request, payload)
    if admission != ("duplicate" if other else "accepted"):
        raise ValueError(f"{tid} has admission {admission}")
    past[who, request] = payload
    typed = AcceptedInput(payload, request, payload) if isinstance(payload, str) else AcceptedPaneAction(payload, request)
    recorder.active = True
    try:
        with patch.object(ws, "handled", wraps=ws.handled) as logged:
            ws.play(typed)
    finally:
        recorder.active = False
    elapsed = round(time.perf_counter() - started, 4)
    pages = {seat: [{"seconds": round(stamp - started, 4), "kind": kind, "value": value}
                    for stamp, kind, value in screen.shown] for seat, screen in screens.items()}
    receipt = game.store.input_outcomes.get(who, request)
    facts = [fact for op in receipt["operations"] for fact in op["result_facts"].get("declaration", [])]
    trace = {"id": tid, "seat": who, "request_id": request, "phase": phase, "input": payload, "admission": admission,
             "before": before, "after": snapshot(game.store), "facts": facts, "receipt": receipt,
             "pages": pages, "seconds": elapsed, "calls": list(recorder.calls), "engine_failure": ws.last_failure if ws.last_crash else None,
             "first_page_seconds": next((r["seconds"] for r in pages[who] if str(r["value"]).strip()), None),
             "interpretation": [{"args": list(c.args), "details": c.kwargs} for c in logged.call_args_list]}
    trace["checks"] = [check(trace, criterion) for criterion in spec.get("checks", [])]
    return trace


def run_arm(game, case, arm, screens, recorder, answers):
    seats = {who: scene_for(game, who, screens) for who in SEATS}
    initial = snapshot(game.store)
    turns, past = [], {}
    for phase in ("setup", "turns"):
        for spec in case.get(phase, []):
            if spec.get("reopen_before"):
                game.reopen(opening=False)
                seats = {who: scene_for(game, who, screens) for who in SEATS}
            answer = answers.get(case["id"], {}).get(spec["id"], {}).get(arm)
            turns.append(turn(game, seats[spec["seat"]], screens, recorder, spec, past, answer, phase))
    final = snapshot(game.store)
    game.reopen(opening=False)
    reopened = snapshot(game.store)
    if final != reopened:
        raise AssertionError("saved consequences changed on reopen")
    return {"id": case["id"], "arm": arm, "setting": case.get("setting"), "class": case.get("class"),
            "initial": initial, "turns": turns, "final": final, "reopened": reopened}


def main(source=None, argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--arm", choices=["both", "graph", "direct"], default="both")
    parser.add_argument("--profile", default="baseline")
    parser.add_argument("--reader-prompt", type=Path)
    parser.add_argument("--answers", type=Path)
    source_name = source.name if source is not None else "existing"
    parser.add_argument("--backend", choices=["stub", source_name], default=source_name if source is not None else "stub")
    parser.add_argument("--seed", type=int, default=200)
    args = parser.parse_args(argv)
    if args.reader_prompt and args.arm == "both":
        parser.error("choose one arm for a replacement prompt")
    cases = read(args.cases)
    cases = cases["cases"] if isinstance(cases, dict) else cases
    if not cases or len({case["id"] for case in cases}) != len(cases):
        parser.error("supply distinct case IDs")
    for case in cases:
        steps = case.get("setup", []) + case["turns"]
        if (not case["turns"] or len({s["id"] for s in steps}) != len(steps)
                or any(s["seat"] not in SEATS or sum(k in s for k in ("text", "pane", "duplicate_of")) != 1 for s in steps)):
            parser.error(f"invalid trial steps in {case['id']}")
    answers = read(args.answers) if args.answers else {}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    if args.output.exists():
        parser.error("output must be a new path")
    with ExitStack() as stack:
        scratch = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix="meravia-declaration-")))
        saves = scratch / "campaigns"
        stack.enter_context(patch.dict(os.environ, MERAVIA_SAVES=str(saves), MERAVIA_LOGS=str(scratch / "logs")))
        import config
        import simlib
        from llm import backend, declaration_graph
        from storage import campaign
        from tools.action_inference import engine_sources
        stack.enter_context(patch.object(campaign, "SAVES_DIR", saves))
        stack.enter_context(patch.object(config, "DECLARATION_READING", "graph"))
        if args.reader_prompt:
            prompt_name = "_GRAPH" if args.arm == "graph" else "_DIRECT"
            stack.enter_context(patch.object(declaration_graph, prompt_name, args.reader_prompt.read_text(encoding="utf-8-sig")))
        if args.backend != "stub" and source is None:
            from llm import llama
            source = llama.from_env()
            source.load()
        live = source if args.backend != "stub" else None
        report = {"status": "running", "profile": args.profile, "seed": args.seed, "backend": live.facts() if live else {"source": "stub"},
                  "reader_prompt_sha256": sha(args.reader_prompt) if args.reader_prompt else None,
                  "answers_sha256": sha(args.answers) if args.answers else None, "packet_sha256": sha(args.cases),
                  "engine_source_sha256": engine_sources(ROOT)[0], "tool_sha256": sha(Path(__file__)), "rows": []}
        args.output.open("x", encoding="utf-8").close()
        save(args.output, report)
        for i, case in enumerate(cases):
            screens = make_screens()
            base = f"trial_{i}_seed"
            with simlib.install(simlib.Stub("warrior", args.seed)), closing(simlib.campaign(base, seed=args.seed, location="parth")) as game:
                prepare_fixture(game, case, screens)
            arms = ("direct", "graph") if i % 2 == 0 else ("graph", "direct")
            for arm in arms if args.arm == "both" else (args.arm,):
                name = f"trial_{i}_{arm}"
                shutil.copytree(saves / base, saves / name)
                stub = simlib.Stub("warrior", args.seed)
                recorder = Recorder(live, stub)
                with patch.object(config, "DECLARATION_READING", arm), simlib.install(stub), \
                        simlib.stand_in(chat=lambda **kwargs: backend.PASS, below=recorder), \
                        closing(simlib.campaign(name, fresh=False)) as game:
                    row = run_arm(game, case, arm, screens, recorder, answers)
                report["rows"].append(row)
                save(args.output, report)
                print(f"{case['id']} {arm} {len(row['turns'])} turns", flush=True)
        report["status"] = "complete"
        save(args.output, report)
    return report


if __name__ == "__main__":
    main()
