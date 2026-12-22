"""Exercise independently frozen declarations through normal play in an isolated campaign each.

python tools/action_inference.py oracle.json --fixtures fixtures.json --out NEW_DIR --reader faithful

The oracle contains version 1 and cases [{id, domain, player, expected, ...}]. A separate
version 1 fixture maps cases by id to {scene, faithful, misleading}. Each plan is a list of
ActionIntent dictionaries. Scene takes location, seed, minutes, optional coins, partner_ware,
partner_role, and a single registered feature {name, kind, what, extra}. "$partner" in a plan
binds to the actual interlocutor. "responses" optionally maps secondary schema titles to
controlled JSON answers. Neither plans nor expected outcomes enter production prompts.

reader_requests.json contains only the actual primary reader's requests, labelled by opaque ids.
Replay a blind reader's JSON {"answers": {"r0001.1": {"actions": [...]}}} with --reader supplied
--answers FILE. --reader live attaches only to an existing game server and uses it for primary
interpretation. --reader live-turn uses that server for every turn chat call and its available
embedder. World creation always uses the seeded stand-in. For an optional dependent turn use
followup_after_reopen: {"player": "Yes.", "when_page_contains": "Buy", "plan": [...]}. The plan
is optional and controlled-only. An unmatched visible condition skips the follow-up.

traces.jsonl can be packed by tools/turn_evidence_pack.py. The private JSON per case preserves the
engine log, raw replies and every submitted model message for independent adjudication against the
untouched oracle. Unknowns are explicit. Running a case does not grade its semantic correctness.
"""
import argparse
from contextlib import ExitStack, closing, redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def engine_sources(root):
    trees = {"character", "core", "data", "engine", "llm", "npc", "scenes", "services", "storage", "ui", "world"}
    if (root / ".git").exists():
        listed = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                                cwd=root, check=True, capture_output=True).stdout
        paths = [Path(os.fsdecode(s)) for s in listed.split(b"\0") if s]
    else:
        paths = [p.relative_to(root) for name in sorted(trees) for p in (root / name).rglob("*") if p.is_file()]
        paths.extend(p.relative_to(root) for p in root.glob("*.py"))
    manifest = {}
    for p in sorted(set(paths), key=Path.as_posix):
        production = len(p.parts) == 1 or p.parts[0] in trees
        if not production or p.parts[:2] in {("data", "replay"), ("data", "measured")} or "__pycache__" in p.parts:
            continue
        if (p.suffix == ".py" or p.parts[0] == "data") and (root / p).is_file():
            manifest[p.as_posix()] = digest(root / p)
    contents = json.dumps(manifest, ensure_ascii=False, separators=(",", ":")).encode()
    return hashlib.sha256(contents).hexdigest(), manifest


def ids(cases):
    seen = set()
    for case in cases:
        key = case["id"]
        if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9_]+", key) or key.casefold() in seen | {
                "run", "reader_requests", "con", "aux", "prn", "nul"}:
            raise ValueError(f"invalid or duplicate case id {key!r}")
        seen.add(key.casefold())
        if not isinstance(case.get("player"), str) or not case["player"].strip() or not case.get("expected"):
            raise ValueError(f"missing frozen declaration or expectation in {key!r}")
    return {case["id"] for case in cases}


def observed(text, source):
    return {"status": "observed", "text": text if isinstance(text, str) else json.dumps(text, ensure_ascii=False),
            "source": source}


def gap(reason):
    return {"status": "unknown", "reason": reason}


def snapshot(game, actor, feature_ref):
    from engine import features, obligations
    store = game.store
    who = store.load_player(actor)
    ch = who.character
    feature = store.load_entity(feature_ref) if feature_ref else None
    return {"actor": actor, "location": who.location, "spot": who.spot, "minutes": store.meta.minutes,
            "coins": ch.coins, "inventory": [i.model_dump(mode="json", exclude_defaults=True) for i in ch.inventory],
            "room": who.room, "room_until": who.room_until, "question": store.load_question(actor),
            "road": who.road,
            "neighbors": list(game.world.neighbors(who.location)),
            "npcs": sorted(({"id": n.id, "location": n.location, "name": n.name} for n in store.npc_rows()),
                           key=lambda n: n["id"]),
            "quotes": [{"ref": e.ref, "state": e.state, "owner": e.owner, "seller": e.links.get("npc"),
                        "terms": e.data.get("terms")} for e in store.find_entities(kind=obligations.family("shop_quote")["kind"], owner=actor)
                       if e.data.get("family") == "shop_quote"],
            "feature": ({"ref": feature.ref, "state": feature.state, "facts": feature.data,
                         "active": features.now_of(feature, store.meta.minutes),
                         "passable": features.open_now(feature, store.meta.minutes, store)[0]} if feature else None)}


def prepare(game, spec):
    from engine import features, inventory, regard
    ws = game.scene
    ws.opening()
    who = ws.player_of(ws.acting)
    if "coins" in spec:
        who.character.coins = spec["coins"]
    for good in spec.get("pack", []):
        who.character.inventory.append(inventory.make_good(good))
    if "coins" in spec or spec.get("pack"):
        game.store.save_player(who, ws.acting)
    if "partner_role" in spec or "partner_ware" in spec:
        sellers = [n for n in ws.present if ("partner_role" not in spec or n.role == spec["partner_role"])
                   and ("partner_ware" not in spec or any(w.id == spec["partner_ware"] for w in ws.wares_of(n)))]
        if len(sellers) != 1:
            raise ValueError(f"fixture needs an identifiable partner, found {len(sellers)}")
        ws.partner = sellers[0]
        regard.meet(ws.partner, ws.acting, ws.minutes)
        game.store.save_npc(ws.partner)
    if "feature" in spec:
        obj = spec["feature"]
        feature = features.register(ws, who.location, obj["name"], obj["kind"], obj["what"], "known",
                                    "authored", extra=obj.get("extra"))
        if spec.get("start_at_feature") is True:
            who.spot = feature.ref
            game.store.save_player(who, ws.acting)
        return feature.ref
    return ""


def followup_matches(instruction, page, state):
    trigger = instruction["when_page_contains"].casefold()
    matches = [s for s in page if trigger in s.casefold()]
    if "require_pending_choice" not in instruction:
        return matches
    expected = instruction["require_pending_choice"]
    question = state.get("question") or {}
    data = question.get("data") or {}
    terms = data.get("purchase_choice") or {}
    exact = question.get("question", "")
    # (c185) The customer's follow-up answers a delivered, still-open purchase choice for their own character.
    if (not exact or data.get("question") != exact or question.get("kind") != "clarify" or data.get("payment_focus") or
            terms.get("actor") != state["actor"] or terms.get("place") != state["location"] or
            any(terms.get(key) != value for key, value in expected.items())):
        return []
    return [s for s in matches if exact.casefold() in s.casefold()]


def exercise(index, case, fixture, args, server, supplied, requests):
    import config
    import simlib
    from llm import backend, embed
    from ui.gui.handoff import AcceptedInput

    key, source, spec = case["id"], case["player"], fixture["scene"]
    seed = spec.get("seed", 88)
    stub = simlib.Stub("warrior", seed)
    log_path = args.out / "logs" / f"turn-{index}.jsonl"
    config.TURN_LOG_PATH, config.TURN_LOG = str(log_path), True
    with ExitStack() as stack:
        stack.enter_context(simlib.install(stub))
        game = stack.enter_context(closing(simlib.campaign(f"action_inference_{index}", seed=seed,
                    minutes=spec.get("minutes", 120), location=spec["location"])))
        feature = prepare(game, spec)
        ws, actor = game.scene, game.scene.acting
        if args.reader in ("faithful", "misleading"):
            stub.plan = [{k: (ws.partner.id if v == "$partner" and ws.partner else v) for k, v in step.items()}
                         for step in fixture[args.reader]]
        for title, value in fixture.get("responses", {}).items():
            if title.endswith("ActionPlan"):
                raise ValueError("a secondary response cannot supply the primary plan")
            setattr(stub, "a_" + title, lambda prompt, options, answer=value: answer)

        calls, faults, embedding_calls = [], [], []
        phase = "turn"
        statement = ""
        prior_conversation = []
        if server:
            def choose_source(**request):
                if args.reader == "live-turn" or backend.current_task() == "interpret_action":
                    return backend.PASS
                return stub.chat(**request)
            # (c185) Passing through the game's source preserves each request's deadline and slot selection.
            live_embed = args.reader == "live-turn" and server.facts().get("embedder")
            stack.enter_context(simlib.stand_in(chat=choose_source, embed=(lambda **kw: backend.PASS) if live_embed else None,
                                                  below=server))
        embedding_available = embed.available()

        def capture(op, req, forward):
            if op == "embed":
                use = {"phase": phase, "texts": len(req), "reader": args.reader}
                embedding_calls.append(use)
                try:
                    output = forward(req)
                except Exception as err:
                    use["error"] = str(err)
                    raise
                use.update(vectors=len(output.vectors), usage=output.usage)
                return output
            if op != "chat":
                return forward(req)
            task = backend.current_task()
            schema = req.schema.model_json_schema()
            primary = task == "interpret_action"
            row = {"task": task, "title": schema.get("title"), "messages": req.messages, "primary": primary, "phase": phase,
                   "reader": args.reader if args.reader == "live-turn" or primary and (
                       phase == "turn" or args.reader == "live") else "controlled"}
            if args.interpretation != "actions":
                row["statement"] = statement
            calls.append(row)
            if primary and phase == "turn":
                tag = f"r{index:04}.{sum(c['primary'] and c['phase'] == 'turn' for c in calls)}"
                row["request_id"] = tag
                if tag.endswith(".1") or args.interpretation != "actions":
                    requests.append({"id": tag, "messages": req.messages, "schema": schema})
            started = time.monotonic()
            try:
                if primary and phase == "turn" and args.reader == "supplied":
                    first = tag if args.interpretation != "actions" else f"r{index:04}.1"
                    if first not in supplied:
                        raise ValueError(f"missing supplied primary answer {first}")
                    if tag != first:
                        row["reader"] = "controlled replay of initial supplied answer after audit or retry"
                    result = backend.Reply(json.dumps(supplied[first], ensure_ascii=False))
                else:
                    result = forward(req)
            except Exception as err:
                row["error"] = f"{type(err).__name__}: {err}"
                if args.reader == "live-turn" or primary and args.reader in ("live", "supplied"):
                    faults.append(row["error"])
                raise
            finally:
                row["elapsed_seconds"] = round(time.monotonic() - started, 3)
            row["reply"] = result.text
            row["finish"], row["usage"] = result.finish, result.usage
            return result

        def play(scene, line, request_id):
            nonlocal statement
            statement = request_id
            stamp = time.monotonic()
            offset = log_path.stat().st_size if log_path.exists() else 0
            last_seq = max((e["seq"] for e in game.store.journal_tail(1)), default=0)
            request = AcceptedInput(line, request_id, line)
            if game.store.input_outcomes.reserve(actor, request_id, line) != "accepted":
                raise RuntimeError("the submission was not accepted")
            readings = []
            first_call = len(calls)
            terminal = io.StringIO()
            with ExitStack() as turn:
                turn.callback(backend.wrap(capture, rank=backend.RECORDER))
                if args.interpretation != "actions":
                    from tools import outcome_adapter
                    turn.enter_context(outcome_adapter.installed(scene, line, readings, args.interpretation,
                                                                recover_checkout=args.recover_checkout,
                                                                posted_checkout=args.posted_checkout))
                # (c185) The real terminal includes views that may be absent from the structured story log.
                with redirect_stdout(terminal):
                    scene.play(request)
            elapsed = time.monotonic() - stamp
            events = [e for e in game.store.journal_tail(6000) if e["seq"] > last_seq]
            if args.interpretation != "actions":
                native = {"previews": "PreviewReading", "contrasts": "ContrastReading", "routes": "RoutePolicy",
                          "choices": "ChoiceReading"}.get(args.interpretation, "OutcomeReading")
                titles = {"RoutePolicy", "SourceRoutePolicy", "ChoiceReading"} if args.interpretation == "composed" else {native}
                if args.interpretation in {"invoices", "assisted"}:
                    titles = {"CounterPurpose", "CheckoutObjection"}
                raw = [{"schema": c["title"], "reply": c.get("reply"), "error": c.get("error")} for c in calls[first_call:]
                       if c.get("primary") and c["title"] in titles]
                if readings:
                    readings[0]["raw"] = raw
                else:
                    readings.append({"candidate": args.interpretation, "origin": "ordinary_intercept",
                                     "reason": "normal play did not request a primary read", "raw": raw})
            return {"source": line, "wall_seconds": round(elapsed, 4), "terminal": terminal.getvalue(), "turn_log": tail(log_path, offset),
                    **({"interpretations": readings} if args.interpretation != "actions" else {}),
                    "after": snapshot(game, actor, feature), "input_outcome": game.store.input_outcomes.get(actor, request_id),
                    "journal": list(reversed(events))}

        if prior := fixture.get("prior_turns"):
            if args.reader != "live-turn":
                raise ValueError("prior_turns requires live-turn to retain the seller's actual voice")
            phase = "setup_conversation"
            for prior_source in prior:
                if not isinstance(prior_source, str) or not prior_source.strip():
                    raise ValueError("each prior_turns entry must be a player declaration")
                prior_conversation.append(play(ws, prior_source, f"prelude-{len(prior_conversation) + 1}"))
            phase = "turn"
        before = snapshot(game, actor, feature)
        request_id = "inference-input"
        measured = play(ws, source, request_id)
        if faults and args.reader == "supplied":
            raise ValueError(f"{key} supplied answer unavailable: {faults[0]}")
        ws = game.reopen(opening=False)
        reopened = snapshot(game, actor, feature)
        retained = game.store.input_outcomes.get(actor, request_id)
        followup = None
        if instruction := fixture.get("followup_after_reopen"):
            line, trigger = instruction["player"], instruction["when_page_contains"]
            if not isinstance(line, str) or not line.strip() or not isinstance(trigger, str) or not trigger.strip():
                raise ValueError("followup_after_reopen requires nonempty player and when_page_contains strings")
            page = [s["text"] for r in measured["turn_log"] for s in r.get("shown", []) if s.get("text")]
            matches = followup_matches(instruction, page, reopened)
            followup = {"source": line, "trigger": trigger, "visible_matches": matches, "status": "condition_not_shown",
                        "counts_as_independent_case": False}
            if matches:
                phase = "reopen_for_followup"
                with ExitStack() as arrival:
                    arrival.callback(backend.wrap(capture, rank=backend.RECORDER))
                    ws.opening()
                if not server:
                    stub.plan = instruction.get("plan", [{"kind": "look"}])
                phase = "followup"
                followup.update(status="played", before=snapshot(game, actor, feature), **play(ws, line, "followup"))
                game.reopen(opening=False)
                followup["reopened"] = snapshot(game, actor, feature)
                followup["reopened_input_outcome"] = game.store.input_outcomes.get(actor, "followup")
    return dict(measured, id=key, reader=args.reader, before=before, reopened=reopened, reopened_input_outcome=retained,
                calls=calls, call_failures=faults, prior_conversation=prior_conversation, followup=followup,
                embeddings={"available": embedding_available, "calls": embedding_calls})


def tail(path, offset):
    if not path.exists():
        return []
    with path.open("rb") as handle:
        handle.seek(offset)
        return [json.loads(line) for line in handle if line.strip()]


def card(detail, case, out):
    key = case["id"]
    base = str(out / (key + ".json")) + "#"
    calls, rows = [c for c in detail["calls"] if c["phase"] == "turn"], detail["turn_log"]
    raw = [r["reply"] for r in calls if r["primary"] and "reply" in r]
    plans = [{k: r[k] for k in ("handled_by", "raw", "final", "repairs", "audit") if k in r} for r in rows]
    writers = [c for c in calls if c["title"] in {"Narration", "TradePassage", "Speech", "RoadPassage", "NPCReply",
               "NPCReplyMany", "NPCReplyPromised", "NPCReplyManyPromised"}]
    shown = [s for r in rows for s in r.get("shown", [])]
    stages = {"input": observed(detail["source"], base + "source"),
              "interpretation": observed({"primary_raw": raw, "engine_logged_interpretation": plans,
                                          **({"candidate":detail["interpretations"]} if "interpretations" in detail else {})}, base + "turn_log,calls")
              if raw or plans else gap("No primary reply or logged interpretation on this input."),
              "committed": observed({"input_outcome": detail["input_outcome"], "journal": detail["journal"],
                          "before": detail["before"], "after": detail["after"]}, base + "input_outcome,journal,before,after")
              if detail["input_outcome"] else gap("No durable input receipt was available."),
              "brief": observed(writers[0]["messages"], base + "calls") if writers else gap("No identified story writer request."),
              "draft": observed(writers[0]["reply"], base + "calls") if writers and "reply" in writers[0]
                      else gap("No identified first story writer reply."),
              "page": observed(detail["terminal"], base + "terminal") if "terminal" in detail else
                      observed("\n".join(s["text"] for s in shown if isinstance(s.get("text"), str)), base + "turn_log/shown")
                      if any("shown" in r for r in rows) else gap("The turn log has no page capture."),
              "reopened": observed(detail["reopened"], base + "reopened")}
    return {"arm": detail["reader"], "session": "inference", "turn": key, "domain": case["domain"],
            "surface": "typed", "stages": stages}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("manifest", type=Path)
    ap.add_argument("--fixtures", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--engine-root", type=Path, default=ROOT)
    ap.add_argument("--reader", choices=("faithful", "misleading", "supplied", "live", "live-turn"), default="faithful")
    ap.add_argument("--answers", type=Path)
    ap.add_argument("--interpretation", choices=("actions", "outcomes", "disclosed", "previews", "contrasts", "routes", "choices", "composed", "invoices", "assisted"), default="actions",
                    help="use the ordinary first reader or experimentally lower a scene-grounded outcome read")
    endpoint = ap.add_mutually_exclusive_group()
    endpoint.add_argument("--attach-dir", type=Path, help="existing game run directory containing server.json")
    endpoint.add_argument("--endpoint", help="existing loopback llama-server URL, reads DND_LLAMA_KEY if required")
    ap.add_argument("--purchase-authority", choices=("on", "off"), help="override the engine's ordinary purchase pilot switch")
    ap.add_argument("--recover-checkout", action="store_true",
                    help="test persisted confirmation for independently grounded, withheld checkout proposals")
    ap.add_argument("--posted-checkout", action="store_true",
                    help="test a direct handoff from a grounded purchase proposal to the existing checkout authority")
    args = ap.parse_args()
    if args.recover_checkout and args.interpretation == "actions":
        ap.error("--recover-checkout requires an alternative interpretation")
    if args.posted_checkout and args.interpretation == "actions":
        ap.error("--posted-checkout requires an alternative interpretation")
    for key in ("manifest", "fixtures", "out", "engine_root", "answers", "attach_dir"):
        if value := getattr(args, key):
            setattr(args, key, value.resolve())
    if (args.reader == "supplied") != bool(args.answers):
        ap.error("--reader supplied requires --answers FILE")
    if args.out == args.engine_root or args.engine_root in args.out.parents or any((p / ".git").exists() for p in args.out.parents):
        ap.error("--out must be a new scratch directory outside the game tree")
    if not (args.engine_root / "simlib.py").is_file():
        ap.error("--engine-root must contain simlib.py")
    manifest, fixtures = read(args.manifest), read(args.fixtures)
    cases = manifest["cases"]
    if manifest.get("version") != 1 or fixtures.get("version") != 1 or not cases or ids(cases) != set(fixtures["cases"]):
        ap.error("the version 1 oracle and fixture must contain the same nonempty set of case ids")
    supplied = read(args.answers)["answers"] if args.answers else {}
    args.out.mkdir(parents=True, exist_ok=False)
    os.environ.update(MERAVIA_SAVES=str(args.out / "campaigns"), MERAVIA_LOGS=str(args.out / "logs"), MERAVIA_NO_SERVER="1")
    os.chdir(args.engine_root)
    sys.path.insert(0, str(args.engine_root))
    import config
    from engine import inventory
    from llm import runtime
    if args.purchase_authority:
        inventory.RULES["verify_purchase_authority"] = args.purchase_authority == "on"
    recovery_hash = None
    if args.recover_checkout:
        if not inventory.RULES.get("verify_purchase_authority"):
            ap.error("--recover-checkout requires purchase authority on")
        from tools import checkout_recovery
        recovery_hash = digest(Path(checkout_recovery.__file__))
    posted_hash = None
    if args.posted_checkout:
        if not inventory.RULES.get("verify_purchase_authority"):
            ap.error("--posted-checkout requires purchase authority on")
        from tools import posted_checkout
        posted_hash = digest(Path(posted_checkout.__file__))
    def git(*cmd):
        return subprocess.run(["git", *cmd], cwd=args.engine_root, capture_output=True, text=True).stdout.strip()
    engine_sha, bodies = engine_sources(args.engine_root)
    write(args.out / "engine-sources.json", bodies)
    switches = ("LOCAL_JOURNEY_AUTHORITY", "SCOPED_JOURNEYS", "RESOLVED_JOURNEY_SEQUENCE", "REGISTERED_OPENING", "CHECKOUT_CHOICE_SHADOW", "LODGING_AGREEMENTS", "OWNED_ACT_AUTHORITY",
                "IMPROVISED_EFFECT_CHOICES", "OBSERVATION_PAGE_TRIAL", "INVESTIGATION_EVIDENCE", "SELLER_PRODUCT_FACTS",
                "PERCEPTION_SUBJECT_AUTHORITY", "SPOKEN_DESTINATIONS", "OWNED_ACT_SEMANTIC", "PACK_OBSERVATION", "SPOKEN_COMMITMENTS")
    run = {"reader": args.reader, "interpretation": args.interpretation, "recover_checkout": args.recover_checkout,
           "posted_checkout": args.posted_checkout, "posted_checkout_sha256": posted_hash,
           "checkout_recovery_sha256": recovery_hash,
           "adapter_sha256": digest(Path(__file__).with_name("outcome_adapter.py")) if args.interpretation != "actions" else None,
           "manifest_sha256": digest(args.manifest), "fixtures_sha256": digest(args.fixtures),
           "manifest": str(args.manifest), "fixtures": str(args.fixtures), "engine_source_sha256": engine_sha,
           "trial_switches": {"DND_" + k: getattr(config, k, None) for k in switches},
           "inventory_switches": {k: v for k, v in inventory.RULES.items() if isinstance(v, bool)},
           "distinct_inputs": len({c["player"] for c in cases}),
           "sampling": "Each case has a fresh campaign. Repeated inputs, paired arms, prelude turns and follow-ups are dependent.",
           "answers_sha256": digest(args.answers) if args.answers else None, "engine_root": str(args.engine_root),
           "head": git("rev-parse", "HEAD"), "worktree": git("status", "--short"), "tool_sha256": digest(Path(__file__)),
           "purchase_authority": inventory.RULES.get("verify_purchase_authority"),
           "secondary_model": "live" if args.reader == "live-turn" else "controlled", "setup_model": "controlled",
           "status": "running", "cases": []}
    write(args.out / "run.json", run)
    requests = []
    with ExitStack() as stack:
        server = None
        if args.reader in ("live", "live-turn"):
            try:
                if args.endpoint:
                    from llm import llama
                    os.environ["DND_LLAMA_URL"] = args.endpoint
                    server = llama.from_env()
                else:
                    server = runtime.attach(args.attach_dir)
                stack.callback(server.close)
                server.load()
                run["live_source"] = server.facts()
                status, props, _, _ = server.chat_server.request("GET", "/props", None, 5.0)
                run["server_reported"] = {k: props[k] for k in ("model_path", "model_alias", "build_info", "total_slots")
                                          if status == 200 and isinstance(props, dict) and k in props}
                write(args.out / "run.json", run)
            except Exception as err:
                run.update(status="unavailable", reason=f"cannot attach to existing server: {err}")
                write(args.out / "run.json", run)
                raise ValueError(run["reason"]) from err
        with (args.out / "traces.jsonl").open("w", encoding="utf-8") as stream:
            for index, case in enumerate(cases, 1):
                try:
                    detail = exercise(index, case, fixtures["cases"][case["id"]], args, server, supplied, requests)
                except Exception as err:
                    run.update(status="interrupted", unfinished_case=case["id"], reason=str(err))
                    write(args.out / "run.json", run)
                    raise
                write(args.out / (case["id"] + ".json"), detail)
                stream.write(json.dumps(card(detail, case, args.out), ensure_ascii=False) + "\n")
                stream.flush()
                run["cases"].append(case["id"])
                write(args.out / "reader_requests.json", {"requests": requests})
                write(args.out / "run.json", run)
    if args.reader == "supplied" and set(supplied) != {r["id"] for r in requests}:
        raise ValueError("supplied answer ids differ from the actual primary requests")
    run["status"] = "complete"
    run["engine_source_sha256_at_finish"] = engine_sources(args.engine_root)[0]
    write(args.out / "run.json", run)
    print(f"{len(cases)} cases, {len(requests)} primary requests, {args.out}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as error:
        sys.exit(str(error))
