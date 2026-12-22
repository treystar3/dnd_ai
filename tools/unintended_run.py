"""(f1000) Lines nobody planned for, played through the real turn: what the game showed, what it kept, and what a later line finds of it.

Each scenario of a script (data/replay/unintended.yaml) is a campaign of its own. Its stage is set through the engine's own writers in one
operation, the campaign is opened as the game opens it, and its steps are played in order: a typed line of either character (`say`), time
passing (`wait`), or the campaign closed and opened again from disk (`reopen`). Everything a judge needs is recorded and nothing is judged:
whether the game honored the act and remembered it is read from the record by a person or a model afterwards.

    python tools/unintended_run.py --stub --out scratch/unintended        the stand-in model, no server
    python tools/unintended_run.py --live --out scratch/unintended        the game's own model server, started as the game starts it
    python tools/unintended_run.py --live --only A01,A02 --out scratch/a  some scenarios; give each process running beside another its own --out
    python tools/unintended_run.py --live --key --out scratch/key         with standing facts in play (data/rules/lasting.yaml enabled)

A scenario (the keys: SCENARIO_KEYS): id, cls and place; seed, minutes (the campaign's clock at the start) and name (the character's); the
texts copied to the record for the judge (TEXTS); `second`, {cls, name}, another character in the same place; `stage` (STAGE_KEYS): parts
[{name, kind, what}], things [{name, what, carried}], people (tools/approaches.py PERSON_KEYS), pack {catalog id: count}, equip [catalog id],
coins (the purse's whole, in copper); and steps, each one of
    {say: a typed line, as: second, tag: setup | act | probe, stub: {plan, act_ruling, reply_extra}}
    {wait: minutes}
    {reopen: true}
`stub` is what the stand-in answers the line with, in simlib's own shapes; an act_ruling may name a target by its name, and the code the
ruling needs is found when the line is played. The real model never sees it.

Under --out: run.json (the model, the script), summary.jsonl (a row a scenario, counted and never judged), and for each scenario
<id>/record.json, <id>/calls.jsonl (every model call whole) and <id>/transcript.md (the page to read first). The scratch saves and logs are
there too. The project's own saves/, logs/, recordings/, data/measured and run/ are never written, and an --out inside them is refused."""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import random
import re
import sys
import time
import traceback
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.approaches import (GUARDED, PERSON_KEYS, _keys, listing, model_source, open_game, pinned, scratch, split_moved, target_row,
                              untouched)

SCRIPT = ROOT / "data" / "replay" / "unintended.yaml"
SECOND = "second"                       # the second character's id
TEXTS = ("class", "origin", "dm", "setup", "honor", "remember", "note")
SCENARIO_KEYS = {"id", "cls", "place", "seed", "minutes", "name", "second", "stage", "steps", *TEXTS}
STAGE_KEYS = {"parts", "things", "people", "pack", "equip", "coins"}
STUB_KEYS = {"plan", "act_ruling", "reply_extra"}
STEP_KEYS = {"say": {"say", "as", "tag", "stub"}, "wait": {"wait"}, "reopen": {"reopen"}}
TAGS = ("setup", "act", "probe")
QUIET = ("status_block", "header", "debug")    # the page's furniture: no part of what a line showed
WHOLE, FIRST = 20, 3                    # a table's changed rows are kept whole up to WHOLE of them, else the FIRST few of each kind
TURN_LEFT_OUT = ("shown", "interpreter")       # kept once, elsewhere in the record: the shown lines, and the calls


# ---------- the script

def load_script(path=SCRIPT) -> list[dict]:
    """The scenarios, checked: an unknown key, a missing one, an id used twice and a step of no kind fail with the entry's name."""
    import simlib
    from core import yamlio
    raw = yamlio.safe_load(Path(path).read_text(encoding="utf-8"))
    _keys(raw, {"scenarios"}, str(path), {"scenarios"})
    seen: set[str] = set()
    for sc in raw["scenarios"]:
        where = f"{path}: scenario {sc.get('id', '?') if isinstance(sc, dict) else '?'}"
        _keys(sc, SCENARIO_KEYS, where, {"id", "cls", "place", "steps"})
        if not re.fullmatch(r"\w+", str(sc["id"])) or sc["id"] in seen:
            raise SystemExit(f"{where}: an id is one word, used once")
        seen.add(sc["id"])
        if "second" in sc:
            _keys(sc["second"], {"cls", "name"}, f"{where} second", {"cls", "name"})
        for cls in (sc["cls"], *([sc["second"]["cls"]] if "second" in sc else [])):
            if cls not in simlib.CLASSES:
                raise SystemExit(f"{where}: {cls!r} is no class ({', '.join(sorted(simlib.CLASSES))})")
        stage = sc.setdefault("stage", {})
        _keys(stage, STAGE_KEYS, f"{where} stage")
        for part in stage.get("parts", []):
            _keys(part, {"name", "kind", "what"}, f"{where} part", {"name", "kind"})
        for thing in stage.get("things", []):
            _keys(thing, {"name", "what", "carried"}, f"{where} thing", {"name"})
        for person in stage.get("people", []):
            _keys(person, PERSON_KEYS, f"{where} person", {"id", "name", "people", "role"})
        for n, step in enumerate(sc["steps"], 1):
            at = f"{where} step {n}"
            kind = kind_of(step, at)
            _keys(step, STEP_KEYS[kind], at)
            if kind == "say":
                _keys(step.get("stub", {}), STUB_KEYS, f"{at} stub")
                if step.setdefault("tag", "act") not in TAGS:
                    raise SystemExit(f"{at}: the tag is one of {', '.join(TAGS)}")
                if step.get("as", SECOND) != SECOND or ("as" in step and "second" not in sc):
                    raise SystemExit(f"{at}: as is {SECOND!r}, and the scenario says who that is")
    return raw["scenarios"]


def kind_of(step: dict, where: str = "step") -> str:
    kinds = [k for k in STEP_KEYS if k in step]
    if len(kinds) != 1:
        raise SystemExit(f"{where}: one of {', '.join(STEP_KEYS)}")
    return kinds[0]


# ---------- what is read around a step

class Tail:
    """The rows a log gained since it was last asked."""

    def __init__(self, path: Path):
        self.path, self.at = path, path.stat().st_size if path.exists() else 0

    def new(self) -> list[dict]:
        if not self.path.exists():
            return []
        with self.path.open("rb") as f:
            f.seek(self.at)
            data = f.read()
        self.at += len(data)
        return [json.loads(line) for line in data.decode("utf-8").splitlines()]


class Printed(io.TextIOBase):
    """Whatever the terminal prints that is no line of the story (a list, a pane's text): the player reads it too."""

    def __init__(self, shown: list):
        self.shown = shown

    def write(self, text: str) -> int:
        if text.strip():
            self.shown.append(("printed", text.strip("\n")))
        return len(text)


@contextlib.contextmanager
def page():
    """What the player is shown, as a list of (kind, text) in order, while the block lasts; a question the game asks is shown and answered
    with nothing."""
    from engine import turnlog
    from ui import console
    shown: list[tuple[str, str]] = []
    was = {name: console.now(name) for name in (*turnlog.SHOWN_KINDS, *QUIET, "ask")}

    def keep(name: str, kind: str):
        def show(*a, **k):
            text = turnlog._shown_text(name, a, k)
            shown.append((kind, text))
            return text if name == "inventory_observation" else None
        return show
    for name, kind in turnlog.SHOWN_KINDS.items():
        console.put(name, keep(name, kind))
    for name in QUIET:
        console.put(name, lambda *a, **k: None)
    console.put("ask", lambda *a, **k: shown.append(("prompt", "(the game waits for an answer; none is given)")) or "")
    try:
        yield shown
    finally:
        for name, fn in was.items():
            console.put(name, fn)


def state_diff(before: dict, after: dict) -> dict:
    """Each table two dumps (storage/statehash.py) differ in: how many rows were added, gone and changed, the rows themselves (`rows`: a
    changed one as it is now), and field by field what moved in each changed one."""
    out = {}
    for table in after:
        old, new = ({r[0]: r for r in dump.get(table, [])} for dump in (before, after))
        changed = [k for k in new if k in old and old[k] != new[k]]
        rows = {"added": [new[k] for k in new if k not in old], "gone": [old[k] for k in old if k not in new], "changed": [new[k] for k in changed]}
        count = {kind: len(found) for kind, found in rows.items()}
        if any(count.values()):
            most = WHOLE if sum(count.values()) <= WHOLE else FIRST
            out[table] = {**count, "rows": {kind: found[:most] for kind, found in rows.items() if found},
                          "moved": {k: moved(old[k][1:], new[k][1:]) for k in changed[:most]}}
    return out


def moved(old, new, path: str = "") -> list[str]:
    """Where two values part, a line each: the path, then before and after. A list's entries are followed by their own id where they
    have one, so an item that leaves a pack is that item and not every one after it."""
    old, new = by_id(old), by_id(new)
    if isinstance(old, dict) and isinstance(new, dict):
        return [line for k in dict.fromkeys([*old, *new]) if old.get(k, "(none)") != new.get(k, "(none)")
                for line in moved(old.get(k, "(none)"), new.get(k, "(none)"), f"{path}.{k}" if path else str(k))]
    return [f"{path}: {short(old, 120)} -> {short(new, 120)}"]


def by_id(value):
    if not isinstance(value, list):
        return value
    return {str((x.get("uid") or x.get("id") or i) if isinstance(x, dict) else i): x for i, x in enumerate(value)}


def short(value, most: int = 220) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
    text = " ".join(text.split())
    return text if len(text) <= most else text[:most - 3] + "..."


def call_row(row: dict) -> dict:
    """A model call in the record: its cost and whether its answer was refused; its words are in calls.jsonl."""
    return {k: row.get(k) for k in ("task", "attempt", "seconds", "tokens")} | {"refused": row.get("error") or ""}


def operations(scene, turn: dict) -> list[dict]:
    """The line's operations as the turn's row names them, each with why it did not stand and the ledger rows it wrote."""
    held = {op.id: op for op in (*scene.line_ops, *scene.line_failed, *scene.line_world_failed, *scene.line_untold)}
    return [{"kind": row["kind"], "state": row["state"], "why": op.failure or op.undone, "rows": op.rows}
            for row in turn.get("ops", []) if (op := held.get(row["id"]))]


# ---------- a scenario

class Play:
    """One scenario's campaign: its scenes by who types (the first character's under ''), and its record as it grows."""

    def __init__(self, scenario: dict, folder: Path, shown: list, stub, seed: int):
        import config
        from core import paths
        from engine import turnlog
        self.sc, self.folder, self.shown, self.stub = scenario, folder, shown, stub
        self.seed = int(scenario.get("seed", seed))
        self.turns, self.calls = Tail(turnlog.path()), Tail(paths.written(config.LOG_PATH))
        self.scenes: dict = {}
        self.record = {**{k: scenario.get(k, "") for k in ("id", *TEXTS)}, "cls": scenario["cls"], "place": scenario["place"],
                       "seed": self.seed, "second": scenario.get("second"), "stage": scenario["stage"], "steps": []}
        self.game = open_game(f"unintended_{scenario['id']}", scenario["cls"], self.seed, int(scenario.get("minutes", 600)), scenario["place"])
        self.scenes[""] = self.game.scene

    def play(self) -> None:
        """The stage, the opening and each step, until one raises: what it raised is kept with it and the scenario ends there."""
        opening = [{"stage": True}, {"open": True}]
        for step in opening + self.sc["steps"]:
            if "crash" in self.measured(step):
                break

    def measured(self, step: dict) -> dict:
        """One step played, and everything it showed, asked of the model and left changed."""
        from storage import statehash
        kind = next(iter(k for k in ("stage", "open", *STEP_KEYS) if k in step))
        rec = {"n": len(self.record["steps"]), "kind": kind, **{k: v for k, v in step.items() if k != "stub"}}
        before = statehash.dump(self.game.store)
        self.shown.clear()
        start = time.perf_counter()
        try:
            with contextlib.redirect_stdout(Printed(self.shown)):
                getattr(self, f"_{kind}")(step, rec)
        except Exception:                                      # (f1000) kept with its step, and the run goes on to the next scenario
            rec["crash"] = traceback.format_exc()
        rec["wall_seconds"] = round(time.perf_counter() - start, 2)
        rec["shown"] = list(self.shown)
        calls = self.calls.new()
        rec["calls"] = [call_row(c) for c in calls]
        rec["state"] = state_diff(before, statehash.dump(self.game.store))
        with (self.folder / "calls.jsonl").open("a", encoding="utf-8", newline="\n") as f:
            f.writelines(json.dumps({"step": rec["n"], **c}, ensure_ascii=False) + "\n" for c in calls)
        self.record["steps"].append(rec)
        return rec

    # ----- the kinds of step

    def _stage(self, step: dict, rec: dict) -> None:
        ws, place = self.scenes[""], self.sc["place"]
        if place not in self.game.world.places:
            raise ValueError(f"no such place: {place!r}")
        ws.restore(place)                                      # (f1000) its own people first, so a staged one joins them
        with ws.operation("unintended", "stage") as op:
            stage(ws, ws.acting, self.sc)
        if op.state != "committed":
            raise RuntimeError(f"the stage did not stand: {op.failure}")

    def _open(self, step: dict, rec: dict) -> None:
        import simlib
        from storage.campaign import PlayerState
        self.scenes[""].opening()
        if second := self.sc.get("second"):
            character, _ = simlib.make_character(second["cls"], random.Random(f"{self.seed}:{SECOND}"))
            state = simlib.copy_for_guest(PlayerState(character=character, location=self.sc["place"], mentor={"never": True}), SECOND)
            state.character.name = second["name"]
            self.game.store.save_player(state, SECOND)
            self.seat_second()

    def _say(self, step: dict, rec: dict) -> None:
        from ui.gui.handoff import AcceptedInput
        scene, words = self.scenes[step.get("as", "")], step["say"]
        if self.stub is not None:
            self.answer(scene, step.get("stub", {}))
        key = f"step_{rec['n']}"
        if (got := self.game.store.input_outcomes.reserve(scene.acting, key, words)) != "accepted":
            raise RuntimeError(f"the input was not accepted: {got}")
        self.turns.new()
        scene.play(AcceptedInput(words, key, words))           # (f1000) as the window hands a line over, whoever typed it
        rows = self.turns.new()
        turn = next((r for r in reversed(rows) if r.get("text") == words), rows[-1] if rows else {})
        rec["turn"] = {k: v for k, v in turn.items() if k not in TURN_LEFT_OUT}
        rec["operations"] = operations(scene, turn)

    def _wait(self, step: dict, rec: dict) -> None:
        self.scenes[""].advance(int(step["wait"]))
        self.scenes[""].save()

    def _reopen(self, step: dict, rec: dict) -> None:
        # (f1000) no save of our own: what the game itself did not save is what a reopen should lose
        self.scenes[""] = self.game.reopen()
        if SECOND in self.scenes:
            self.seat_second()

    def seat_second(self) -> None:
        """The second character's scene over their saved row, with who is here as they find it."""
        from engine import actor
        from ui import console
        scene = self.game.session.scene(self.game.catalog, self.game.store.load_player(SECOND), out=console.channel())
        with actor.bind(scene.actor):
            scene.restore(scene.player_of(SECOND).location)
        self.scenes[SECOND] = scene

    def answer(self, scene, spec: dict) -> None:
        """The stand-in's answers to the next line; a ruling's target named by name becomes the code the engine offers."""
        from engine import targets
        self.stub.plan = spec.get("plan")
        self.stub.reply_extra = self.stub.decide_extra = None
        if reply := spec.get("reply_extra"):
            self.stub.reply_extra = reply
            self.stub.decide_extra = {k: v for k, v in reply.items() if k not in ("speech", "gesture")}
        ruling = spec.get("act_ruling")
        if ruling and ruling.get("changes"):
            offered = targets.targets_for(scene, scene.acting)
            ruling = {**ruling, "changes": [{**ch, "target": getattr(target_row(offered, ch["target"]), "code", ch["target"])}
                                            for ch in ruling["changes"]]}
        self.stub.act_ruling = ruling

    def write(self) -> dict:
        """The record and the page, and the scenario's row of the summary."""
        (self.folder / "record.json").write_text(json.dumps(self.record, ensure_ascii=False, indent=1, default=str), encoding="utf-8", newline="\n")
        (self.folder / "transcript.md").write_text(transcript(self.record), encoding="utf-8", newline="\n")
        return summary_row(self.record)


def stage(ws, actor_id: str, scenario: dict) -> None:
    """The scenario's starting facts, each by the engine's own writer, inside the caller's operation."""
    from engine import equipment, features, inventory, items, objects, purse
    from npc.models import NPC
    store, place, plan, me = ws.store, scenario["place"], scenario["stage"], ws.player_of(actor_id)
    me.character.name = scenario.get("name", me.character.name)
    for part in plan.get("parts", []):
        features.register(ws, place, part["name"], part["kind"], part.get("what", ""), "known", "staged", extra={"holds": "none"})
    for thing in plan.get("things", []):
        made = objects.make(store, place, thing["name"], thing.get("what", ""), made_by="staged", minute=ws.minutes)
        if thing.get("carried") and (why := objects.take(store, made, actor_id, ws.minutes)):
            raise ValueError(f"{thing['name']} cannot be carried: {why}")
    for good, count in plan.get("pack", {}).items():
        for item in [inventory.make_good(good, count)] if good in inventory.GOODS else [items.make(good) for _ in range(count)]:
            ws.to_pack(item)
    for base in plan.get("equip", []):
        item = ws.to_pack(items.make(base)).kept
        said = equipment.equip(me.character, item)
        if equipment.slot_of(me.character, item) is None:
            raise ValueError(f"{base} cannot be equipped: {said}")
    if "coins" in plan:
        amount = int(plan["coins"]) - me.character.coins
        purse.move(me.character, amount, "find" if amount > 0 else "loss", say="")
    if people := plan.get("people"):
        for person in people:
            store.save_npc(NPC(location=place, protected=True, **{"tier": "known", **person}))
        row = store.load_place(place)
        row.residents = [*row.residents, *(p["id"] for p in people)]
        store.save_place(row)
    store.save_player(me)


# ---------- what is written of it

def faulted(turn: dict) -> bool:
    """(f1000) The game's own fault in a line, in the line's operations or the world's: rolled back, so nothing else shows it."""
    return bool(turn.get("crashed") or any(w.get("crash") for w in turn.get("world_failed", [])))


def summary_row(record: dict) -> dict:
    """The mechanical counts of a scenario: what happened, never whether it was right."""
    from engine import act
    steps, said = record["steps"], [s for s in record["steps"] if s["kind"] == "say"]
    changed: dict = {tag: {} for tag in TAGS}
    for s in said:
        for table, d in s["state"].items():
            changed[s["tag"]][table] = changed[s["tag"]].get(table, 0) + d["added"] + d["gone"] + d["changed"]
    return {"id": record["id"], "class": record["class"], "steps": len(steps), "lines": len(said),
            "unsettled": [s["n"] for s in steps if any(act.A["unsettled"] in text for _, text in s["shown"])],
            "refusals": [{"step": s["n"], "why": r.get("why", "")} for s in said for op in s.get("operations", []) for r in op["rows"]
                         if r.get("kind") == "refused"],
            "rolled_back": [s["n"] for s in said if any(op["state"] == "rolled_back" for op in s.get("operations", []))],
            "faults": [s["n"] for s in said if faulted(s.get("turn", {}))],
            "act_rows": sum(changed["act"].values()), "probe_rows": sum(changed["probe"].values()), "rows_by_table": changed,
            "calls": sum(len(s["calls"]) for s in steps), "model_seconds": round(sum(c["seconds"] for s in steps for c in s["calls"]), 1),
            "wall_seconds": round(sum(s["wall_seconds"] for s in steps), 1), "crashed": any("crash" in s for s in steps)}


def state_lines(state: dict) -> list[str]:
    out = []
    for table, d in state.items():
        for kind in ("added", "gone"):
            out += [f"{table} {kind}: {short(row)}" for row in d["rows"].get(kind, [])]
        out += [f"{table} changed: {key}: {line}" for key, lines in d["moved"].items() for line in lines]
        kept = sum(len(rows) for kind, rows in d["rows"].items() if kind != "changed") + len(d["moved"])
        if (more := d["added"] + d["gone"] + d["changed"] - kept) > 0:
            out.append(f"{table}: {more} more")
    return out


def engine_lines(step: dict) -> list[str]:
    """What the engine did with a step, a line each: the reading, the operations, the rows, the calls."""
    out = []
    if turn := step.get("turn"):
        out.append(f"handled by {turn.get('handled_by')}; read as {short(turn.get('raw', []))}")
        if turn.get("final") != turn.get("raw"):
            out.append(f"played as {short(turn.get('final', []))}")
        out += [f"repair: {short(r)}" for r in turn.get("repairs", [])]
        out += [f"deed {d['kind']}: {d['fate']}" + (f" ({d['reason']})" if d.get("reason") else "") for d in turn.get("deeds", [])]
    for op in step.get("operations", []):
        if op["rows"] or op["state"] != "stood" or op["kind"].startswith("action:"):
            out.append(f"operation {op['kind']}: {op['state']}" + (f" ({op['why']})" if op["why"] else ""))
            out += [f"  {r.get('kind')}: {short(r.get('say') or {k: v for k, v in r.items() if k != 'kind'})}" for r in op["rows"]]
    out += [f"state: {line}" for line in state_lines(step["state"])] or ["state: nothing changed"]
    out += [f"call {c['task']}: {c['seconds']} s" + (f", refused: {short(c['refused'])}" if c["refused"] else "") for c in step["calls"]]
    return out


def transcript(record: dict) -> str:
    """The scenario as a page to read: how it was set, then each step as typed, as shown and as the engine kept it."""
    second = record["second"]
    out = [f"# {record['id']} ({record['class']})", "", f"Place: {record['place']}. Character: {record['cls']}."
           + (f" Second character: {second['name']}, {second['cls']}." if second else "")]
    out += [f"\n{key.capitalize()}: {record[key]}" for key in TEXTS if key != "class" and record[key]]
    out += ["\nStaged:", *(f"- {key}: {short(value, 600)}" for key, value in record["stage"].items()), *([] if record["stage"] else ["- nothing"])]
    for s in record["steps"]:
        if s["kind"] == "say":
            head = f"{second['name'] if 'as' in s else 'The character'} types ({s['tag']}): {s['say']}"
        else:
            head = {"stage": "The stage is set", "open": "The campaign opens", "wait": f"{s.get('wait')} minutes pass",
                    "reopen": "The campaign is saved, closed and opened again"}[s["kind"]]
        out += ["", f"## {s['n']}. {head}", "", "SHOWN:", *(f"> [{kind}] {text}".replace("\n", "\n> ") for kind, text in s["shown"])]
        out += [] if s["shown"] else ["> (nothing)"]
        if s["kind"] != "stage":
            out += ["", "ENGINE:", "", *(f"    {line}" for line in engine_lines(s))]
        if "crash" in s:
            out += ["", "CRASHED:", "", *(f"    {line}" for line in s["crash"].splitlines())]
    return "\n".join(out) + "\n"


# ---------- the run

def run(scenarios: list[dict], out: Path, *, live: bool = False, attach: bool = False, seed: int = 1000, script=SCRIPT, say=print,
        key: bool = False) -> list[dict]:
    """Every scenario played and written under `out`; the summary's rows. `key`: with standing facts in play, for this run alone."""
    import config
    from engine import lasting
    out = Path(out).resolve()
    rows = []
    with scratch(out), pinned(), patch.object(config, "KEEP_FULL_LOGS", True), patch.dict(lasting.L, {"enabled": key or lasting.enabled()}):
        stub, undo, server = model_source(not live, seed, attach=attach, out=out / "server", say=say)
        try:
            about = {"model": server.report() if server is not None else "stub", "script": str(script), "seed": seed, "lasting": lasting.enabled(),
                     "started": time.strftime("%Y-%m-%d %H:%M:%S"), "scenarios": [sc["id"] for sc in scenarios]}
            (out / "run.json").write_text(json.dumps(about, indent=1, default=str), encoding="utf-8", newline="\n")
            with page() as shown, (out / "summary.jsonl").open("w", encoding="utf-8", newline="\n") as summary:
                for sc in scenarios:
                    folder = out / sc["id"]
                    folder.mkdir(exist_ok=True)
                    (folder / "calls.jsonl").write_text("", encoding="utf-8")
                    if stub is not None:
                        stub.rng.seed(f"{seed}:{sc['id']}")    # (f1000) a scenario plays the same alone or among others
                    play = Play(sc, folder, shown, stub, seed)
                    try:
                        play.play()
                    finally:
                        rows.append(play.write())
                        play.game.close()
                    summary.write(json.dumps(rows[-1], ensure_ascii=False) + "\n")
                    summary.flush()
                    say(f"  {sc['id']}: {rows[-1]['steps']} steps, {rows[-1]['wall_seconds']} s" + (", CRASHED" if rows[-1]["crashed"] else "")
                        + (f", FAULT at step {', '.join(map(str, rows[-1]['faults']))}" if rows[-1]["faults"] else ""))
        finally:
            undo()
    return rows


def main(argv=None) -> int:
    from tools import runtime_cli
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    model = ap.add_mutually_exclusive_group(required=True)
    model.add_argument("--stub", action="store_true", help="the stand-in model, no server")
    model.add_argument("--live", action="store_true", help="the game's own model server, its logs under --out/server")
    runtime_cli.add_args(ap)
    ap.add_argument("--script", type=Path, default=SCRIPT)
    ap.add_argument("--out", type=Path, required=True, help="everything the run writes, its scratch saves and logs too")
    ap.add_argument("--only", default="", help="scenario ids, with commas between")
    ap.add_argument("--key", action="store_true", help="with standing facts in play (data/rules/lasting.yaml enabled), for this run alone")
    ap.add_argument("--seed", type=int, default=1000, help="for a scenario that names none")
    a = ap.parse_args(argv)
    if a.attach and not a.live:
        ap.error("--attach joins the open game's server for --live")
    out = a.out.resolve()
    if any(out.is_relative_to(ROOT / own) for own in GUARDED):
        ap.error(f"--out is inside the project's own {', '.join(GUARDED)}")
    scenarios = load_script(a.script)
    only = [x.strip() for x in a.only.split(",") if x.strip()]
    if odd := sorted(set(only) - {sc["id"] for sc in scenarios}):
        ap.error(f"--only names no scenario of the script: {', '.join(odd)}")
    before = listing()
    rows = run([sc for sc in scenarios if not only or sc["id"] in only], out, live=a.live, attach=a.attach, seed=a.seed, script=a.script,
               key=a.key)
    crashed = [r["id"] for r in rows if r["crashed"]]
    faults = [r["id"] for r in rows if r["faults"]]
    print(f"{len(rows)} scenario(s) under {out}" + (f"; crashed: {', '.join(crashed)}" if crashed else "")
          + (f"; faulted: {', '.join(faults)}" if faults else ""))
    _, touched = split_moved(untouched(before, listing()), a.live and not a.attach)
    if touched:                                                 # (f1000) the records stand; whose write it was, the listing cannot say
        raise SystemExit("the project's own folders changed while the run went, by another process or a fault here:\n  " + "\n  ".join(touched[:10]))
    return 1 if crashed or faults else 0


if __name__ == "__main__":
    raise SystemExit(main())
