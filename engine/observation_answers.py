"""Viewer-scoped evidence for the observation experiment (c125)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field, replace

from pydantic import BaseModel

from engine import actor, encounter_prose, encounters, hygiene, ledger, operation, phantoms, voice_rules


def mode() -> str:
    return voice_rules.V["observation_answers"]["mode"]


def problems(settings):
    if not isinstance(settings, dict) or settings.get("mode") not in ("off", "count", "engine", "composed"):
        return ["voice.yaml observation_answers.mode needs off, count, engine or composed"]
    wording = settings.get("wording", {})
    if not isinstance(wording, dict) or not isinstance(wording.get("unknown"), str) or "{source}" not in wording["unknown"]:
        return ["voice.yaml observation_answers.wording.unknown needs the player's source"]
    return [f"voice.yaml needs observation_answers.wording.{key}" for key in
            ("unseen", "no_trail", "sight_trail", "one_awake", "many_awake", "one_asleep", "many_asleep", "concealed", "lured",
             "previous_close", "previous_distant", "withdrew")
            if not isinstance(wording.get(key), list) or not wording[key] or
            not all(isinstance(s, str) and s.strip() for s in wording[key])]


def words():
    return voice_rules.V["observation_answers"]["wording"]


def unknown(question) -> str:
    source = hygiene.undash(hygiene.unstage(hygiene.unnote(question.source))).strip()
    return words()["unknown"].format(source=source)


def trace(viewer, route, **details):
    # (c125) Trace only the actor currently writing this turn, without marking any ledger row told.
    active = actor.registers().open_turn
    if mode() != "off" and active is not None and actor.who() == viewer:
        active.setdefault("observations", []).append(dict(viewer=viewer, route=route, **details))


def position(ws, phase):
    if mode() != "off":
        me = ws.player_of(ws.acting)
        hunt = me.hunt or {}
        trace(ws.acting, phase, minute=ws.minutes, place=me.location, contact=hunt.get("stage", ""),
              subjects=[f.get("identity", {}).get("story_id") for f in hunt.get("foes", [])], combat=bool(ws.combat))


class Phrasing(BaseModel):
    selections: list[int]


def compose(clauses, mode_name):
    if not clauses:
        return ""
    selected = [options[0] for options in clauses]
    if mode_name == "composed" and any(len(options) > 1 for options in clauses):
        from llm.errors import LLMError
        from llm.gateway import generate
        try:
            reading = generate("narrate", "Choose one phrasing from each list, in order, for a natural RPG passage. "
                               "Return its zero-based index in selections. Each list is a required fact.",
                               json.dumps(clauses, ensure_ascii=False), Phrasing, temperature=0.4, retries=1)
            indices = reading.selections
            if len(indices) == len(clauses) and all(0 <= i < len(opts) for i, opts in zip(indices, clauses)):
                selected = [opts[i] for i, opts in zip(indices, clauses)]
        except LLMError:
            pass
    return " ".join(dict.fromkeys(selected))


@dataclass
class Beat:
    viewer: str
    clauses: list[tuple[str, ...]] = field(default_factory=list)
    questions: list[dict] = field(default_factory=list)
    rows: list[dict] = field(default_factory=list)
    sighting: dict = field(default_factory=dict)
    trail: dict = field(default_factory=dict)
    writer_clauses: list[tuple[str, ...]] = field(default_factory=list)
    time_questions: list = field(default_factory=list)

    def add(self, *options):
        if options and options not in self.clauses:
            self.clauses.append(options)

    def describe(self, *options):
        self.add(*options)
        if options not in self.writer_clauses:
            self.writer_clauses.append(options)


def refers_to(question, observation, world):
    if not observation or question.referent not in ("quarry", "trail") or question.scope in ("another_group", "previous_group"):
        return False
    named = phantoms.named(question.subject or question.source, world.bestiary, strict=False)
    if observation.stage in ("tracks", "lost_tracks") and (named or question.scope == "individual"):
        return False
    if any(name.casefold() != observation.name.casefold() for name in named):
        return False
    return question.scope != "individual" or observation.count == 1


def last_sighting(ws, viewer, place, subjects):
    # (c125) A previous range belongs to exactly the group and character that saw it on the page.
    for op in reversed(ws.store.load_operations()["ops"]):
        if op.get("actor") == viewer:
            for row in reversed(op.get("rows", [])):
                if row.get("of") != viewer:
                    continue
                if (row.get("kind") == "moved" or row.get("quarry_stage") in ("lost", "lost_tracks") or
                        row.get("quarry_stage") and row.get("ref") and row["ref"] not in subjects):
                    return {}
                if (row.get("place") == place and row.get("seen_subjects") == subjects and isinstance(row.get("seen_close"), bool)):
                    return row
    return {}


def last_trail_find(ws, viewer, place, subject):
    # (c126) A sign the character saw is remembered separately from a sighting of its hidden maker.
    lost = False
    for op in reversed(ws.store.load_operations()["ops"]):
        if op.get("actor") != viewer:
            continue
        for row in reversed(op.get("rows", [])):
            if row.get("of") != viewer:
                continue
            stage = row.get("quarry_stage")
            if row.get("kind") == "moved" or stage and row.get("place") != place:
                return None, False
            if stage in ("sight", "lost") or stage == "tracks" and row.get("ref"):
                return None, False
            if stage == "lost_tracks":
                lost = True
            seen = row.get("seen_subjects") or []
            if (len(seen) == 1 and isinstance(seen[0], str) and seen[0].startswith("trail:")
                    and row.get("place") == place):
                if (not subject or seen[0] == subject) and isinstance(row.get("seen_minute"), int):
                    return row["seen_minute"], lost
                return None, False
    return None, False


def trail_evidence(ws, viewer, current):
    me = ws.player_of(viewer)
    hunt = me.hunt or {}
    if ws.combat or hunt and (hunt.get("stage") != "tracks" or hunt.get("place") != me.location):
        return {}, {}
    if any(row.get("kind") == "moved" or row.get("quarry_stage") in ("sight", "lost") for row in current):
        return {}, {}
    foes = hunt.get("foes") or []
    ref = (foes[0].get("identity") or {}).get("story_id") if foes else None
    subject = f"trail:{ref}" if ref else ""
    found_now = bool(ref and hunt["minutes"] == ws.minutes and any(
        row.get("quarry_stage") == "tracks" and row.get("place") == me.location and row.get("ref") == ref
        for row in current))
    stamp = dict(of=viewer, place=me.location, seen_subjects=[subject], seen_minute=ws.minutes) if found_now else {}
    minute, lost = (ws.minutes, False) if found_now else last_trail_find(ws, viewer, me.location, subject)
    if hunt and minute != hunt["minutes"]:
        minute = None
    fresh = encounters.E["trail"]["fresh_minutes"]
    if hunt:
        usable = ws.minutes - hunt["minutes"] <= fresh
    elif minute is not None and (lost or ws.minutes - minute > fresh):
        usable = False
    elif any(row.get("quarry_stage") == "lost_tracks" and row.get("place") == me.location for row in current):
        usable = False
    else:
        return {}, {}
    facts = {"trail_status": "usable" if usable else "lost"}
    if usable:
        facts["quarry_unseen"] = True
    if found_now:
        facts["found_tracks"] = True
    follow = next((row for row in reversed(current) if row.get("activity") == "follow_trail" and row.get("place") == me.location), None)
    if follow:
        facts["follow_minutes"] = follow["elapsed_minutes"]
    if minute is not None and ws.minutes >= minute:
        facts["minutes_since_witnessed_find"] = ws.minutes - minute
    return facts, stamp


def capture(ws, viewer, questions, *, step_kind="", route="world"):
    treatment = mode()
    if treatment == "off" or viewer != ws.acting:
        return None
    op = operation.current()
    rows = ledger.this_turn()
    me = ws.player_of(viewer)
    attentive = step_kind == "look" and getattr(getattr(ws, "step", None), "approach", "") == "attentive_watch"
    waits = [r for r in rows if (step_kind == "wait" or attentive and r.get("activity") == "attentive_watch")
             and r.get("of") == viewer and r.get("place") == me.location
             and r.get("wait_line") and not r.get("told") and not r.get("interrupted") and
             (op is None or r.get("op") == op.id)]
    if treatment == "count":
        trace(viewer, route, step=step_kind, minute=ws.minutes, place=me.location,
              source_operation=op.id if op else "", contact=(me.hunt or {}).get("stage", ""))
        return None
    observation = encounter_prose.read(ws, viewer, rows)
    hunt = me.hunt or {}
    ids = [f.get("identity", {}).get("story_id") for f in hunt.get("foes", [])]
    valid_trail = bool(hunt and hunt.get("place") == me.location and hunt.get("stage") == "tracks"
                       and ws.minutes - hunt["minutes"] <= encounters.E["trail"]["fresh_minutes"])
    sight = bool(observation and observation.stage == "sight")
    current = [r for r in rows if r.get("of") == viewer and not r.get("told") and (op is None or r.get("op") == op.id)]
    changes = [r for r in current if observation and
               (r.get("place") == me.location and r.get("quarry_stage") == observation.stage or
                ids and r.get("ref") == ids[0] and r.get("observation") and not r.get("guarded"))]
    makers = sight and ids and any(r.get("activity") == "sighted_trail_makers" and r.get("ref") == ids[0] for r in changes)
    if not (questions or waits or changes):
        return None
    if step_kind in ("ability", "other", "search") and not changes:
        return None
    source_lines = encounters.CREATURE_RULES["observation"]
    beat = Beat(viewer)
    for row in waits:
        if row.get("activity") == "attentive_watch":
            beat.trail["watch_minutes"] = row["elapsed_minutes"]
            beat.describe(row["wait_line"])
        else:
            beat.add(row["wait_line"])
        beat.rows.append(row)
    withdrew = next((r for r in current if r.get("withdrew_from") and r.get("place") == me.location), None)
    if withdrew:
        beat.add(*words()["withdrew"])
    # (c125) A sighting or trail changed by this step is shown before any inference about it.
    relevant = any(refers_to(q, observation, ws.world) for q in questions)
    trail_questions = [q for q in questions if q.referent == "trail" and q.scope in ("unspecified", "current_group")
                       and q.sense in ("sight", "other") and not phantoms.named(q.subject or q.source, ws.world.bestiary, strict=False)]
    if trail_questions or observation and observation.stage in ("tracks", "lost_tracks") and (waits or relevant or changes):
        trail, stamp = trail_evidence(ws, viewer, current)
        if trail:
            beat.trail.update(trail)
            beat.sighting = stamp
            if trail["trail_status"] == "lost":
                beat.describe(source_lines["lost_tracks"])
    if observation and (waits or relevant or changes):
        report = replace(observation, watched=False, wounds=())
        if report.stage != "tracks" or valid_trail:
            add = beat.describe if report.stage in ("tracks", "lost_tracks") and "trail_status" in beat.trail else beat.add
            add(report.summary())
            if valid_trail:
                add(*words()["unseen"])
            if sight and ids and all(ids):
                beat.sighting = dict(of=viewer, place=me.location, seen_subjects=sorted(ids),
                                     seen_close=observation.close, seen_minute=ws.minutes)
        watch = next((r for r in reversed(changes) if r.get("observation")), {})
        if sight and (waits or watch):
            condition = ("one_" if observation.count == 1 else "many_") + ("asleep" if observation.asleep else "awake")
            beat.add(*words()[condition])
        if watch.get("concealed"):
            beat.add(*words()["concealed"])
        if watch.get("observation") == "draw_closer":
            beat.add(*words()["lured"])
        for wound in observation.wounds:
            if changes:
                beat.add(wound)
        beat.rows.extend(changes)
    if withdrew and not valid_trail:
        beat.add(*words()["no_trail"])
        beat.rows.append(withdrew)
    for q in questions:
        resolved = False
        related = refers_to(q, observation, ws.world)
        if q.property == "range" and q.time in ("change", "earlier") and related and sight and beat.sighting:
            earlier = last_sighting(ws, viewer, me.location, beat.sighting["seen_subjects"])
            if earlier:
                beat.add(*words()["previous_close" if earlier["seen_close"] else "previous_distant"])
        if q.time == "current" and related and observation:
            if q.referent == "trail" and q.property == "identity" and q.sense == "sight" and q.scope != "individual" and makers:
                resolved = True
            elif q.property == "visibility" and q.referent == "quarry" and q.sense in ("sight", "other"):
                if not sight:
                    beat.add(*words()["unseen"])
                resolved = True
            elif q.property == "tracks" and q.sense in ("sight", "other"):
                if valid_trail:
                    beat.add(source_lines["tracks"])
                else:
                    if sight:
                        beat.add(*words()["sight_trail"])
                    beat.add(*words()["no_trail"])
                resolved = True
            elif q.property == "range" and sight and q.sense in ("sight", "other"):
                resolved = True
            elif q.property == "group_size" and q.scope == "current_group" and sight and q.sense == "sight":
                resolved = True
            elif q.property == "rest" and sight and q.sense in ("sight", "other"):
                key = ("one_" if observation.count == 1 else "many_") + ("asleep" if observation.asleep else "awake")
                beat.add(*words()[key])
                resolved = True
            elif q.property == "wounds" and sight and observation.wounds and q.sense in ("sight", "other"):
                for line in observation.wounds:
                    beat.add(line)
                resolved = True
        if q.property == "elapsed" and q.referent == "self" and waits:
            resolved = True
        if q in trail_questions:
            if q.property in ("tracks", "visibility") and q.time == "current" and "trail_status" in beat.trail:
                resolved = True
            if q.property == "time_since_finding" and "minutes_since_witnessed_find" in beat.trail:
                beat.time_questions.append(q)
                resolved = True
        if not resolved:
            beat.add(unknown(q))
        beat.questions.append(dict(source=q.source, subject=q.subject, referent=q.referent, property=q.property,
                                   sense=q.sense, time=q.time, scope=q.scope, answered=resolved))
    trace(viewer, route, source_operation=op.id if op else "", minute=ws.minutes, place=me.location,
          subject_ids=ids, questions=beat.questions, clauses=beat.clauses)
    return beat if beat.clauses else None


def publish(ws, beat):
    from ui import console
    if beat.viewer != ws.acting:
        return
    if beat.trail and beat.writer_clauses:
        positions = [i for i, clause in enumerate(beat.clauses) if clause in beat.writer_clauses]
        first, last = min(positions), max(positions)
        contiguous = len(positions) == last - first + 1
        if contiguous:
            available = {"tracks": "trail_status", "time_since_finding": "minutes_since_witnessed_find", "elapsed": "watch_minutes"}
            facts = {**beat.trail, "questions": [q["property"] for q in beat.questions if q["answered"]
                                                  and available.get(q["property"]) in beat.trail]}
            if not beat.time_questions:
                facts.pop("minutes_since_witnessed_find", None)
            factual = compose(beat.clauses[first:last + 1], "engine")
            fallback = " ".join([factual, *(unknown(q) for q in beat.time_questions)])
            written = fallback
            if mode() == "composed":
                from engine.trail_writer import render
                written = render(facts, fallback)
            passage = compose([*beat.clauses[:first], (written,), *beat.clauses[last + 1:]], "engine")
            used_fallback = written == fallback
        else:
            passage = compose([*beat.clauses, *((unknown(q),) for q in beat.time_questions)], "engine")
            used_fallback = True
        # (c126) A later beat can restart this passage, so its original answer evidence must stay intact.
        delivered = [dict(q, answered=False) if used_fallback and q["property"] == "time_since_finding" else q
                     for q in beat.questions]
        trace(beat.viewer, "observation_display", facts=beat.trail, fallback=used_fallback, questions=delivered)
    else:
        passage = compose(beat.clauses, mode())
    console.narrate(passage)
    ws.note_shown(passage)
    ws.remember_narration(passage)
    for row in beat.rows:
        if row.get("wait_line"):
            ledger.mark_wait_shown(row)
        else:
            row["told"] = True
    if beat.sighting:
        ledger.add("happened", **beat.sighting)
    ws._wrote_turn = True


def for_step(ws, route):
    if mode() == "off":
        return None
    from llm.observation_reading import questions_for
    step = ws.step
    kind = getattr(step, "kind", "")
    if kind not in ("", "look", "search", "wait", "ability", "other"):
        return None
    if kind in ("ability", "other") and getattr(step, "approach", "") not in ("draw_closer", "withdraw"):
        return None
    return capture(ws, ws.acting, questions_for(step, ws.acting), step_kind=kind, route=route)
