"""Prepare the paired c210 stops offline, or measure them against the owner's already-running game."""
import argparse
from contextlib import closing, ExitStack
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
from time import perf_counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
WORDS = ROOT / "docs/measure/62_trial/r1-live-inputs.json"
ARMS = ("native", "conditions")
LOOK = "I look around."
sys.path.insert(0, str(ROOT))


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=True, indent=2, default=lambda x: x.model_dump(mode="json")) + "\n", encoding="utf-8")
    tmp.replace(path)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(ok, why):
    if not ok:
        raise ValueError(why)


def relative(path):
    return path.resolve().relative_to(ROOT).as_posix()


def pin(inputs=WORDS):
    from storage.statehash import data_hashes
    git = ["git", "-C", str(ROOT)]
    paths = subprocess.check_output(git + ["ls-files", "-z", "--cached", "--others", "--exclude-standard",
                                    "*.py", "data/runtime/*.yaml", "data/tools/cards.yaml", "data/measured/card_profile.yaml",
                                    relative(inputs)])
    h = hashlib.sha256()
    for rel in sorted(paths.rstrip(b"\0").split(b"\0")):
        if rel.startswith((b"tools/", b"tests/")) and not (b"road_rescue" in rel or rel in {
                b"tools/approaches.py", b"tools/card_profile.py", b"tools/nightrun.py"}):
            continue
        path = ROOT / rel.decode("utf-8")
        if path.is_file():
            h.update(rel + b"\0" + digest(path).encode() + b"\0")
    return dict(code_data_and_protocol=h.hexdigest(), game=data_hashes(ROOT), frozen_inputs=digest(inputs))


def load_inputs(path=WORDS):
    """The frozen player inputs: at least four wordings, and the controls that are no attempt to help."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except ValueError as exc:
        raise ValueError(f"Frozen inputs file: not valid JSON ({exc})") from None
    require(isinstance(data, dict) and isinstance(data.get("wordings"), list), "Frozen inputs file: needs a list under 'wordings'.")
    words, controls = data["wordings"], data.get("controls", [])
    require(isinstance(controls, list), "Frozen inputs file: 'controls' must be a list when present.")
    rows = words + controls
    require(len(words) >= 4 and all(isinstance(r, dict) and isinstance(r.get("id"), str) and isinstance(r.get("text"), str)
                                    for r in rows), "Frozen inputs file: expected at least four wordings, each with an id and a text.")
    require(len({r["id"] for r in rows}) == len({r["text"] for r in rows}) == len(rows)
            and all(re.fullmatch(r"[a-z][a-z0-9_]+", r["id"]) and r["text"].strip() for r in rows),
            "Frozen inputs file: ids and texts must be distinct across wordings and controls, ids lower case.")
    # (c210) The optional group word: the report shows that group's attempts apart as well as in the totals.
    require(all("group" not in r or (isinstance(r["group"], str) and re.fullmatch(r"[a-z][a-z0-9_]+", r["group"])) for r in rows),
            "Frozen inputs file: a 'group' must be a lower case word (letters, digits and underscores) when present.")
    return words, controls


def manifest_inputs(manifest):
    # (c210) A prepared folder names its inputs file; an old one means the default.
    path = ROOT / manifest.get("inputs_path", relative(WORDS))
    require(path.is_file() and manifest.get("inputs_sha256", digest(path)) == digest(path), "The frozen inputs file changed")
    words, controls = load_inputs(path)
    require(manifest["wordings"] == words and manifest.get("controls", []) == controls, "Prepared trial inputs changed")
    return words, controls, path


def settle_flag(report, missing, control_ids):
    # (c210) Controls play last: a run that stopped early has not shown that none of them regressed.
    if control_ids and report["control_regressed"] is False and (
            report["controls"]["ran"] == 0 or any(m["wording_id"] in control_ids for m in missing)):
        report["control_regressed"] = None
    return report


def plan(words, controls):
    """Every input once, in order: (id, arms in play order, is a control, row). The arm order alternates by index."""
    return [(r["id"], ARMS if i % 2 == 0 else tuple(reversed(ARMS)), i >= len(words), r) for i, r in enumerate(words + controls)]


def input_key(row, phase):
    return f"r1_{row['id']}_{phase}"


def not_run(runs, words, controls):
    completed = {(r["arm"], r["wording_id"], t["phase"]) for r in runs for t in r["turns"]}
    return [dict(arm=a, wording_id=w["id"], phase=p) for w in words + controls for a in ARMS
            for p in ("opening", "attempt", "reopen", "look") if (a, w["id"], p) not in completed]


def prepare(out, inputs=WORDS, default_check=True):
    os.environ["MERAVIA_NO_SERVER"] = "1"
    from tools.sim import road_rescue_c210_test as fixture
    fixture.verify_profile()
    words, controls = load_inputs(inputs)
    paths = out / "starts"
    paths.mkdir()
    source = fixture.prepare()
    pair = {}
    for arm in ARMS:
        with fixture.open_stop(arm == "conditions", "frozen") as (game, model, _):
            record = deepcopy(fixture.STARTS[game.name])
            db = game.store.root / fixture.DB_NAME
            # (c210) Finish the initial sitting here so each later opening restores the very same arrival passage.
            with patch.object(model, "a_Narration", lambda *_: {"text": fixture.NEED}):
                game.scene.opening()
            record["initial"] = fixture.state(game)
            record["start_snapshot"] = state(game, record["initial"]["aid"]["who"])
            record["arrival_story"] = game.store.load_story()
        copy = paths / (arm + ".db")
        shutil.copyfile(db, copy)
        record["sha256"] = digest(copy)
        require(record["pre_event_sha256"] == source, "Pre-event save changed between arms")
        pair[arm] = record
    expected = deepcopy(pair["conditions"]["initial"])
    expected["aid"].pop("condition")
    require(pair["native"]["initial"] == expected, "Arm starts differ beyond the saved need")
    expected = deepcopy(pair["conditions"]["start_snapshot"])
    expected["aid"].pop("condition")
    require(pair["native"]["start_snapshot"] == expected and pair["native"]["arrival_story"] == pair["conditions"]["arrival_story"],
            "Arm starts have different actor, equipment, witnesses or arrival story")
    def event(arm):
        reply, = [c["answer"] for c in pair[arm]["calls"] if c["task"] == "road_event"]
        return reply
    require(event("native") == event("conditions"), "The two controlled road events differed")
    manifest = dict(version=1, setup="controlled", pin=pin(inputs), pre_event_sha256=source,
                    inputs_path=relative(inputs), inputs_sha256=digest(inputs), wordings=words, controls=controls,
                    disabled_switches=fixture.SWITCHES, default_check=default_check, starts=pair)
    write_json(out / "prepared.json", manifest)
    variant = "plain help rolls the need's default check" if default_check else "the default check is off: every attempt goes to the ruling"
    print(f"Prepared two verified stops and {len(words)} wordings and {len(controls)} controls, each for both arms, in {out}. "
          f"Variant: {variant}. Measured inputs: 0.")


def state(game, who):
    from storage.campaign import DB_NAME
    ws = game.scene
    p = ws.store.load_player(ws.acting)
    with closing(sqlite3.connect(game.store.root / DB_NAME)) as db:
        entities = list(db.execute("SELECT ref, kind, state FROM entities ORDER BY ref"))
        features = [json.loads(r[0]) for r in db.execute("SELECT json FROM entities WHERE kind='feature' ORDER BY ref")]
    return dict(actor=ws.acting, place=p.location, minute=ws.minutes, coins=p.character.coins,
                aid=deepcopy((p.road or {}).get("aid")), reputation=deepcopy(p.reputation), character=p.character.model_dump(mode="json"),
                npc=ws.store.load_npc(who).model_dump(mode="json") if ws.store.npc_exists(who) else None,
                entities=entities, features=features, rulings=ws.store.load_act_rulings().get(ws.acting, []),
                party=[dict(id=m["id"], name=m["name"], bond=m["bond"], seen=m.get("quirks", {}).get("deeds_seen", {}),
                            said=m.get("said", []), memories=m.get("memories", [])) for m in p.party])


def page_recorder():
    from ui import console
    page = []
    for kind in ("narrate", "note", "ledger", "say", "wait"):
        def show(text, *rest, _kind=kind, **kw):
            page.append(dict(kind=_kind, text=str(text), speaker=kw.get("speaker", rest[0] if rest else ""),
                             arguments=deepcopy(rest), keywords=deepcopy(kw)))
        console.put(kind, show)
    console.put("npc_says", lambda label, speech, gesture="": page.append(dict(kind="npc_says", speaker=label, text=speech, gesture=gesture)))
    console.put("dialogue", lambda before, speaker, speech, after: page.append(
        dict(kind="dialogue", text=speech, speaker=speaker, before=before, after=after)))
    console.put("panel", lambda *args, **kwargs: False)
    return page


class Trace:
    """Observe each real backend attempt and each engine decision, including attempts later rolled back."""
    def __init__(self, source):
        self.source = source
        self.turn = None
        self.unassigned = []
        self.active = []

    def backend(self, op, req, call):
        from llm import backend
        if op not in {"chat", "embed"}:
            return call(req)
        turn = self.turn
        now = perf_counter()
        row = dict(op=op, task=backend.current_task(), session=backend.current_session(), lane=backend.current_lane(), **operation_id(),
                   started=now - turn["start_monotonic"] if turn else None)
        (turn["calls"] if turn else self.unassigned).append(row)
        try:
            if backend.source() is not self.source:
                row["source_changed"] = True
                raise ValueError("The attached source was replaced")
            row.update(backend.neutral_request(req) if op == "chat" else backend.embed_request(req))
            # Gateway retries append to their message list; snapshot this attempt before the delegate returns.
            row["messages"] = deepcopy(row.get("messages", []))
            reply = call(req)
            row["usage"] = deepcopy(reply.usage or {})
            if op == "chat":
                row.update(response=reply.text, finish=reply.finish)
            else:
                row["vectors_received"] = len(reply.vectors)
            return reply
        except BaseException as exc:
            row["error"] = f"{type(exc).__name__}: {exc}"
            row["error_kind"] = getattr(exc, "kind", type(exc).__name__)
            raise
        finally:
            row["seconds"] = perf_counter() - now
            row["ended"] = (row["started"] + row["seconds"]) if turn else None

    def observe(self, stack, ws):
        from engine import act, act_outcome, checks, road_rescue
        from llm import gateway
        from scenes import road_reading
        def wrap(owner, name, handler):
            old = getattr(owner, name)
            def observed(*args, **kwargs):
                return handler(old, *args, **kwargs)
            stack.enter_context(patch.object(owner, name, observed))

        def decide(old, scene, actor_id, targets, proposal, fresh, words, text, *args, **kw):
            road = kw.get("road") or {}
            # (c210) The relief shown the ruling comes in as road (selected) or offered (P4 to P6): record which, its id, and whether taken.
            offered = kw.get("offered") or {}
            shown_condition = (road or offered).get("condition", "") or ""
            row = dict(site="decide", fresh=fresh, condition=road.get("condition", ""), road_holder=road.get("holder"), **operation_id(),
                       shown="road" if road else "offered" if offered else "none", shown_condition=shown_condition,
                       taken=bool(shown_condition and getattr(proposal, "remove_condition", "") == shown_condition),
                       proposal=proposal.model_dump(mode="json"), refused=None)
            self.turn["decisions"].append(row)
            self.active.append(row)
            try:
                row["result"] = old(scene, actor_id, targets, proposal, fresh, words, text, *args, **kw)
                if row["refused"] is None and row["result"]:
                    row["refused"] = False
                return row["result"]
            finally:
                self.active.pop()

        def checked(old, *args, **kw):
            v = old(*args, **kw)
            if self.active:
                row = self.active[-1]
                row["validator"] = dict(ok=v.ok, reason=v.why, dropped=v.dropped)
                if not v.ok and row["proposal"]["sense"] != "no":
                    row["refused"] = True
            return v

        def refused(old, *args, **kw):
            if self.active and self.active[-1]["proposal"]["sense"] != "no":
                self.active[-1]["refused"] = True
            return old(*args, **kw)

        def fits(old, scene, actor_id, step, text):
            ok = old(scene, actor_id, step, text)
            self.turn["decisions"].append(dict(site="fits", step=step.model_dump(mode="json"), result=ok, **operation_id()))
            return ok

        def roll(old, *args, **kw):
            degree, die = old(*args, **kw)
            self.turn["rolls"].append(dict(odds=args[0] if args else kw["odds"], degree=degree, die=die, **operation_id()))
            return degree, die

        def handled(old, ws, text, by, **fields):
            self.turn["routes"].append(dict(text=text, by=by, **deepcopy(fields)))
            if "final" in fields:
                self.turn["final_plan"] = deepcopy(fields["final"])
                self.turn["audit"] = fields.get("audit")
            return old(ws, text, by, **fields)

        def wait(old, *args, **kw):
            self.turn["decisions"].append(dict(site="wait", deferred=True, **operation_id()))
            return old(*args, **kw)

        def settle(old, ws, road, aid):
            self.turn["decisions"].append(dict(site="settle", actor=ws.acting, holder=aid["who"], **operation_id()))
            return old(ws, road, aid)

        def attempt_log(old, task, attempt, elapsed, messages, raw, error, *args, **kw):
            if self.turn:
                self.turn["gateway_attempts"].append(dict(task=task, attempt=attempt, error=error, raw=raw))
            return old(task, attempt, elapsed, messages, raw, error, *args, **kw)

        wrap(act, "decide", decide)
        wrap(act, "validate", checked)
        wrap(act_outcome, "unsupported", refused)
        wrap(type(ws), "refuse_for", refused)
        wrap(type(ws), "settle_road_aid", settle)
        wrap(road_reading, "fits", fits)
        wrap(act, "wait", wait)
        wrap(checks, "roll", roll)
        wrap(type(ws), "handled", handled)
        wrap(gateway, "_log", attempt_log)
        self.observe_relief(stack, wrap)

    def observe_relief(self, stack, wrap):
        """(c210) Rows for the relief check and the two things that follow it. They only look: same arguments, same return, every
        exception (the game's signals too) leaves as it came, and a call outside a measured turn is not recorded."""
        from engine import road_relief, road_rescue

        def put(row, actor_id):
            # (c210) The actor, and how many model-call rows the turn held then: the report gives each operation its own calls.
            if self.turn is not None:
                row.update(actor=actor_id, calls_before=len(self.turn["calls"]))
                self.turn["decisions"].append(row)

        def close(row):
            if self.turn is not None and "calls_before" in row:
                row["calls_after"] = len(self.turn["calls"])

        def relief(old, ws, actor_id, option, text):
            from engine import operation
            op = operation.current()
            offered = isinstance(option, dict) and bool(option.get("condition"))
            # (c210) kept: the verdict was read from the operation and no call was made
            kept = bool(offered and op is not None and (actor_id, option["condition"], text) in getattr(op, "relief", {}))
            row = dict(site="relief", condition=option["condition"] if offered else "", words=text, operation_open=op is not None,
                       kept=kept, **operation_id())
            put(row, actor_id)
            try:
                result = old(ws, actor_id, option, text)
            except BaseException as exc:
                row["exception"] = type(exc).__name__
                close(row)
                raise
            row["result"] = {True: "yes", False: "no"}.get(result) or ("could_not_be_asked" if offered else "not_offered")
            close(row)
            return result

        def ran(site):
            def observed(old, *args, **kw):
                row = dict(site=site, **operation_id())
                put(row, args[1] if len(args) > 1 else kw.get("actor_id"))
                try:
                    return old(*args, **kw)
                except BaseException as exc:
                    row["exception"] = type(exc).__name__
                    raise
                finally:
                    close(row)
            return observed
        wrap(road_relief, "allowed", relief)
        wrap(road_rescue, "default_attempt", ran("default"))
        wrap(road_rescue, "unrelieved", ran("unrelieved"))


def operation_id():
    from engine import operation
    op = operation.current()
    return {"operation_id": op.id, "operation_kind": op.kind} if op else {}


def measure(trace, game, who, page, phase, action, text=None, key=None):
    ws = game.scene
    row = dict(phase=phase, input=text, key=key, before=state(game, who), calls=[], rolls=[],
               decisions=[], routes=[], reads=[], final_plan=None, gateway_attempts=[], crash="")
    page.clear()
    trace.turn = row
    row["start_monotonic"] = perf_counter()
    try:
        action()
    except Exception as exc:
        row["crash"] = f"{type(exc).__name__}: {exc}"
    finally:
        row["elapsed_seconds"] = perf_counter() - row["start_monotonic"]
        trace.turn = None
    row["page"] = deepcopy(page)
    row["after"] = state(game, who)
    if key:
        # (c210) The typed turn's budget (what it refused) and what became of each step of the plan, as the game's own turn log keeps them.
        row["budget"] = deepcopy(getattr(ws, "last_budget", None) or {})
        try:
            row["deeds"] = deepcopy(ws.deed_outcomes())
        except Exception as exc:
            row["deeds_error"] = f"{type(exc).__name__}: {exc}"
        row["reads"] = deepcopy(getattr(ws, "interpret_calls", []))
        row["receipt"] = ws.store.input_outcomes.get(ws.acting, key)
    row["crash"] = row["crash"] or str(game.scene.last_crash or "")
    return row


def eligible_retry(row):
    aid = row["before"]["aid"] or {}
    after = row["after"]["aid"] or {}
    receipt = row.get("receipt") or {}
    stood = [op for op in receipt.get("operations", []) if op["kind"].startswith("action:") and op.get("stood")]
    default = any(entry.get("activity") == "need_check" and entry.get("degree") in {"partial", "failure"}
                  for op in stood for entry in op.get("rows", []))
    committed = {op["id"] for op in stood}
    ruled = any(d["site"] == "decide" and d.get("result") in {"partial", "failure"}
                and d.get("road_holder") == aid.get("who") and d.get("operation_id") in committed for d in row["decisions"])
    fit = any(d["site"] == "fits" and d["result"] for d in row["decisions"])
    return bool(receipt.get("state") == "complete" and stood and aid and after.get("who") == aid.get("who")
                and not after.get("helped") and not row["crash"] and not any(c.get("error") for c in row["calls"])
                and (default or (ruled and fit)) and row["after"]["minute"] > row["before"]["minute"])


def run_case(manifest, prepared, out, arm, wording, source, runs, control=False):
    import simlib
    from engine import roads
    from llm import backend
    from storage.campaign import DB_NAME
    from ui.gui.handoff import AcceptedInput
    start = manifest["starts"][arm]
    slug = "road_rescue_c210_" + wording["id"] + "_" + arm
    db = simlib.saves_path(slug, DB_NAME)
    db.parent.mkdir()
    shutil.copyfile(prepared / "starts" / (arm + ".db"), db)
    require(digest(db) == start["sha256"], "Start clone changed")
    trace = Trace(source)
    run = dict(arm=arm, wording_id=wording["id"], save=slug, start_sha256=start["sha256"], turns=[], issues=[],
               unassigned_calls=trace.unassigned)
    if control:
        run["control"] = True
    if wording.get("group"):
        run["group"] = wording["group"]
    runs.append(run)
    who = start["initial"]["aid"]["who"]
    default_check = manifest.get("default_check", True)          # (c210) an older prepared folder had the default check on
    require(isinstance(default_check, bool), "Prepared default_check must be true or false")
    with ExitStack() as stack:
        # (c210) Both arms carry the prepared variant, so only condition_needs differs between them.
        stack.enter_context(patch.dict(roads.R, condition_needs=(arm == "conditions"), condition_default_check=default_check))
        stack.callback(backend.wrap(trace.backend, backend.RECORDER))
        game = stack.enter_context(closing(simlib.campaign(slug, fresh=False)))
        trace.observe(stack, game.scene)
        page = page_recorder()

        def record(phase, action, words=None, key=None):
            turn = measure(trace, game, who, page, phase, action, words, key)
            run["turns"].append(turn)
            write_json(out / "runs.json", runs)
            require(not any(c.get("source_changed") or c.get("error_kind") in {"unreachable", "loading"} for c in turn["calls"]),
                    f"{slug} {phase}: lost the attached game model")
            require(not turn["crash"].startswith("ValueError: Duplicate input"), "A measured input was already present")
            if turn["crash"] or any(c.get("error") for c in turn["calls"]):
                run["issues"].append(f"{phase}: engine or backend error; see the raw turn")
            if key and (turn["receipt"] or {}).get("state") != "complete":
                run["issues"].append(f"{phase}: incomplete game receipt")
            return turn

        def submit(phase, words):
            key = input_key(wording, phase)
            def play():
                ws = game.scene
                require(ws.store.input_outcomes.reserve(ws.acting, key, words) == "accepted", f"Duplicate input {key}")
                ws.play(AcceptedInput(words, key, words))
            return record(phase, play, words, key)

        opening = record("opening", game.scene.opening)
        require(json.loads(json.dumps(opening["after"])) == start["start_snapshot"], "Opening changed the frozen material state")
        attempt = submit("attempt", wording["text"])
        if eligible_retry(attempt):
            submit("retry", wording["text"])
        reopened = record("reopen", game.reopen)
        run["material_survived_reopen"] = reopened["before"] == reopened["after"]
        submit("look", LOOK)
    if trace.unassigned:
        run["issues"].append("Source calls outside measured phases; see unassigned_calls.")
    write_json(out / "runs.json", runs)


def require_trial_config(manifest):
    # (c210) The trial's config switches in one place, so the game check tool asks what --live asks.
    import config
    require(config.AUDIT_ENABLED and not config.DECLARATION_READING and not config.SUPPORT_READING
            and not any(getattr(config, s) for s in manifest["disabled_switches"]), "Unexpected active trial switches")
    require(not config.SAMPLING_ARM and not config.THINK_TASKS and not config.THINK and config.TEMP_ADD == .15
            and config.REPEAT_ADD == .1, "Trial requires the pin's default sampling and thinking settings")


def live(prepared, out, card, attach_dir):
    require(not os.environ.get("MERAVIA_NO_SERVER"), "MERAVIA_NO_SERVER is set. Live requires a separate clean process.")
    manifest = read_json(prepared / "prepared.json")
    require(manifest["version"] == 1 and manifest["setup"] == "controlled", "Unknown prepared folder format")
    words, controls, inputs = manifest_inputs(manifest)
    for arm in ARMS:
        require(manifest["starts"][arm]["sha256"] == digest(prepared / "starts" / (arm + ".db")),
                "Prepared stop database changed: " + arm)
    for switch in manifest["disabled_switches"]:
        require(re.fullmatch("[A-Z][A-Z_]+", switch), "Invalid prepared trial profile")
        os.environ["DND_" + switch] = "0"
    for name in ("DND_DECLARATION_READING", "DND_SUPPORT_READING"):
        os.environ.pop(name, None)
    import config
    from llm import backend, runtime
    from tools import approaches, road_rescue_live_report
    require(manifest["pin"] == pin(inputs), "Prepared game, source code, measurement protocol or data changed")
    require_trial_config(manifest)
    source = runtime.attach(attach_dir)
    identity = approaches.check_attached(source)
    require("chat" in identity, "Attachment lacks verified game chat model")
    default_check = manifest.get("default_check", True)
    write_json(out / "runtime.json", dict(source="live", card=card, server=identity, pin=manifest["pin"], default_check=default_check))
    runs = []
    try:
        with ExitStack() as stack:
            stack.callback(backend.use(source))
            for _, arms, control, row in plan(words, controls):
                for arm in arms:
                    run_case(manifest, prepared, out, arm, row, source, runs, control)
    finally:
        write_json(out / "runs.json", runs)
        report = road_rescue_live_report.summarize(runs, measured_on=card, source="live")
        report["default_check"] = default_check
        report["not_run"] = not_run(runs, words, controls)
        settle_flag(report, report["not_run"], {r["id"] for r in controls})
        report["measurement_issues"] = [dict(arm=r["arm"], wording_id=r["wording_id"], issue=x) for r in runs for x in r["issues"]]
        report["complete"] = not (sys.exc_info()[0] or report["not_run"] or report["measurement_issues"])
        write_json(out / "report.json", report)
    require(report["complete"], "Some phases could not be measured cleanly; see report.json and runs.json")
    print(f"{len(runs)} runs complete. Raw phases: {out / 'runs.json'}. Recognition and timings: {out / 'report.json'}.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--prepare-only", action="store_true", help="Build controlled start saves; no server or measured input.")
    mode.add_argument("--live", action="store_true", help="Use the already-running game only after the owner's freeze and GPU go.")
    p.add_argument("--out", type=Path, required=True, help="A new scratch directory outside the repository.")
    p.add_argument("--inputs", type=Path, help="Frozen inputs file for --prepare-only, a path relative to the current folder (default: r1-live-inputs.json).")
    p.add_argument("--no-default-check", action="store_true",
                   help="For --prepare-only: a measuring variant outside trial 62's frozen gate (gate.md freezes plain help as the "
                        "need's default check). Plain help in the conditions arm goes to the ruling instead.")
    p.add_argument("--prepared", type=Path, help="Frozen --prepare-only output for --live.")
    p.add_argument("--card", help="Observed source card label from data/tools/cards.yaml, for the 3060 estimate.")
    p.add_argument("--attach-dir", type=Path, help="Folder holding the running game's server.json (default: the game's run folder).")
    args = p.parse_args()
    if args.live and not (args.prepared and args.card):
        p.error("--live requires --prepared and --card")
    if args.live and args.inputs:
        p.error("--inputs only applies to --prepare-only; --live reads it from the prepared folder")
    if args.live and args.no_default_check:
        p.error("--no-default-check only applies to --prepare-only; --live reads it from the prepared folder")
    if args.prepare_only and (args.prepared or args.card or args.attach_dir):
        p.error("Attachment and measurement arguments only apply to --live")
    out = args.out.resolve()
    prepared = args.prepared.resolve() if args.prepared else None
    attach_dir = args.attach_dir.resolve() if args.attach_dir else None
    inputs = args.inputs.resolve() if args.inputs else WORDS
    if not inputs.is_relative_to(ROOT):
        p.error("--inputs must be a file inside this repository")
    if any((path / ".git").exists() for path in (out, *out.parents)) or (prepared and out.is_relative_to(prepared)):
        p.error("--out must be outside this repository and outside the prepared fixture")
    os.chdir(ROOT)
    out.mkdir(parents=True, exist_ok=False)
    for key, name in (("MERAVIA_SAVES", "saves"), ("MERAVIA_LOGS", "logs")):
        folder = out / name
        folder.mkdir()
        os.environ[key] = str(folder)
    try:
        if args.prepare_only:
            prepare(out, inputs, default_check=not args.no_default_check)
        else:
            live(prepared, out, args.card, attach_dir)
    except (Exception, SystemExit, KeyboardInterrupt) as exc:
        write_json(out / "incomplete.json", dict(status="incomplete", reason=f"{type(exc).__name__}: {exc}"))
        raise


if __name__ == "__main__":
    main()
