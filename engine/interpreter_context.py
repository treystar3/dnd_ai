"""(c160) The action reader's bounded view of one character's earlier submissions and published page."""
from __future__ import annotations

from contextlib import contextmanager
import re
from typing import Literal

from pydantic import BaseModel, Field

from engine.candidates import I


def excerpt(text, limit):
    words = " ".join(text.split())
    if len(words) <= limit:
        return words
    if limit == 1:
        return "…"
    cut = (limit - 1) // 2
    return words[:cut] + "…" + words[-(limit - cut - 1):]


def page(calls, *, price_note="", support_note="", declaration_note=""):
    """Only the actor's displayed words, including labeled receipts. Raw ledger and pane data stay out."""
    from engine import quirks
    limit = I["recent_inputs"]["excerpt_chars"]
    out = []
    for name, args, kw in calls:
        def arg(index, field):
            return args[index] if index < len(args) else kw.get(field, "")

        if name == "note" and price_note and arg(0, "message") == price_note:
            out.append(("listed_price", excerpt(price_note, limit)))
        elif name == "note" and support_note and arg(0, "message") == support_note:
            out.append(("support_result", excerpt(support_note, limit)))
        elif name == "note" and declaration_note and arg(0, "message") == declaration_note:
            out.append(("declaration", excerpt(declaration_note, limit)))
        elif name in {"narrate", "ledger"}:
            text = arg(0, "message" if name == "ledger" else "text")
            if text:
                out.append(("narration" if name == "narrate" else "ledger", excerpt(text, limit)))
        elif name == "inventory_observation":
            view = arg(0, "view")
            names = [row["name"] for key in ("items", "keys", "carried", "equipped") for row in view[key]]
            out.append(("inventory", excerpt(", ".join(names) or "INVENTORY", limit)))
        elif name == "dialogue":
            speaker, speech = arg(1, "speaker"), arg(2, "speech")
            before, after = arg(0, "before"), arg(3, "after")
            if before:
                out.append(("narration", excerpt(before, limit)))
            if speech:
                out.append(("speech", excerpt(f"{speaker}: {speech}", limit)))
            if after:
                out.append(("narration", excerpt(after, limit)))
        elif name in {"npc_says", "say"}:
            if name == "npc_says":
                speaker, speech, gesture = arg(0, "label"), arg(1, "speech"), arg(2, "gesture")
                if gesture:
                    out.append(("narration", excerpt(f"{speaker} {gesture}", limit)))
            else:
                speaker = arg(1, "speaker")
                for para in arg(0, "text").splitlines():
                    if quirks.acted(para):
                        out.append(("narration", excerpt(quirks.acted_words(para), limit)))
                    elif para.strip():
                        out.append(("speech", excerpt(f"{speaker}: {para}" if speaker else para, limit)))
                continue
            if speech:
                out.append(("speech", excerpt(f"{speaker}: {speech}" if speaker else speech, limit)))
    return out


@contextmanager
def published_output(name):
    """A stand-in or an input's closing notice goes directly through the gate, outside an operation."""
    from ui import console
    ch = console.channel()
    original = ch.get(name)
    shown = []

    def watch(*args, **kwargs):
        result = original(*args, **kwargs)
        if name == "note":
            words = args[0] if args else kwargs.get("text", kwargs.get("message", ""))
            if words:
                shown.append(("note", excerpt(words, I["recent_inputs"]["excerpt_chars"])))
        else:
            shown.extend(page([(name, args, kwargs)]))
        return result

    ch.set(name, watch)
    try:
        yield shown
    finally:
        ch.set(name, original)


def accumulate(turns, op, actor, submitted=None):
    """Advance the projection alongside its operation, preserving the extra prior turn during a reread."""
    if op.get("actor") != actor or not actor:
        return
    steps, kind, text = op["steps"], op["kind"], op["text"]
    if text.startswith("#") or kind == "world:open" or kind.startswith("command:"):
        return
    rules = I["recent_inputs"]
    new_turn = not turns or turns[-1]["steps"] != steps
    if new_turn:
        if not (text.strip() and (kind in {"line", "clarify"} or kind.startswith("action:"))):
            return
        turns.append({"steps": steps, "submitted": excerpt(submitted or text, rules["input_chars"]), "outcomes": []})
        del turns[:-(rules["turns"] + 1)]
    turn = turns[-1]
    if kind.startswith("action:"):
        turn["single_action"] = kind.partition(":")[2] if "single_action" not in turn else ""
    if new_turn and kind.startswith("action:") and op.get("inspection_ref"):
        turn["inspection"] = {"op": op["id"], "ref": op["inspection_ref"]}
    elif "inspection" in turn:
        from engine.operation import players_own
        if kind == "passage" and turn["inspection"]["op"] == op.get("inspection_source"):
            turn["inspection"]["passage"] = op["id"]
        elif kind != "passage" and players_own(kind):
            turn.pop("inspection")
    if kind == "line" or kind.startswith("action:"):
        for row in op["rows"]:
            if row.get("of", actor) != actor or ("visible_to" in row and f"character:{actor}" not in row["visible_to"]) or row.get("proposed"):
                continue                             # (f878) a sale waiting on its card is no failed step for the reader
            detail = row.get("why") if row["kind"] in {"refused", "failed"} else ""
            detail = detail or row.get("say") or (row.get("facts") or {}).get("what")
            outcome = {"kind": row["kind"]}
            if detail:
                outcome["detail"] = excerpt(str(detail), rules["excerpt_chars"])
            turn["outcomes"].append(outcome)
            del turn["outcomes"][:-rules["outcomes"]]
    return turn


def previous(record, actor):
    cache = record.get("recent_inputs", {})
    if actor in cache:
        return cache[actor]
    turns = []
    for op in record["ops"]:
        accumulate(turns, op, actor)
    return turns


def committed(record, op, submitted, decision=None, passage_source=""):
    actor = op["actor"]
    if not actor:
        return
    turns = previous(record, actor)
    if passage_source and op["kind"] == "passage" and turns and turns[-1]["steps"] == op["steps"]:
        if (turns[-1].get("inspection") or {}).get("op") == passage_source:
            op["inspection_source"] = passage_source
    turn = accumulate(turns, op, actor, submitted)
    if turn is not None:
        if decision and op["kind"] == "action:" + decision["kind"]:
            choices = turn.setdefault("decisions", [])
            choices.append(decision)
            del choices[:-I["actions_per_line"]]
        record.setdefault("recent_inputs", {})[actor] = turns
        return True


def published(record, actor, steps, op_id, excerpts, replace):
    for turn in record.get("recent_inputs", {}).get(actor, ()):
        if turn["steps"] == steps:
            focus = turn.get("inspection")
            from_inspection = focus and op_id and op_id in (focus["op"], focus.get("passage"))
            shown = turn.setdefault("page", [])
            if replace:
                shown[:] = [entry for entry in shown if entry[0] != op_id]
                if from_inspection:
                    focus.pop("shown", None)
            for kind, words in excerpts:
                if from_inspection and kind in {"ledger", "narration"} and words.strip():
                    focus["shown"] = True
                shown.append([op_id, kind, words])
                same = [i for i, entry in enumerate(shown) if entry[1] == kind]
                if len(same) > I["recent_inputs"]["excerpts_per_kind"]:
                    del shown[same[0]]
            return True
    return False


def inspection_focus(turns, unshown, current):
    """(c161) Only the preceding submission's acknowledged inspection can resolve a later reference."""
    if not turns or (current is not None and turns[-1]["steps"] >= current):
        return ""
    focus = turns[-1].get("inspection") or {}
    return focus["ref"] if focus.get("shown") and focus["op"] not in unshown and focus.get("passage") not in unshown else ""


def recovered(record, op_id, receipt, excerpts):
    """(c160) Older pending pages have no projection marker. Recover only from the original attributed operation."""
    actor, steps = receipt.get("actor"), receipt.get("steps")
    if not actor or steps is None:
        return False
    if not receipt.get("reader_input"):
        original = next((op for op in record["ops"] if op.get("id") == op_id), None)
        if not original or (original.get("actor"), original.get("steps"), original.get("kind")) != (actor, steps, receipt.get("kind")):
            return False
        kind = original["kind"]
        if kind == "world:open" or kind.startswith("command:") or original.get("text", "").startswith("#"):
            return False
        turns = previous(record, actor)
        if not any(turn["steps"] == steps for turn in turns):
            return False
        record.setdefault("recent_inputs", {})[actor] = turns
    return published(record, actor, steps, op_id, excerpts, replace=True)


def visible(turns, unshown, current, *, decisions=False):
    out = []
    for turn in turns:
        if current is not None and turn["steps"] >= current:
            continue
        item = {k: turn[k] for k in ("submitted", "outcomes")}
        if turn.get("single_action"):
            item["attempted_kind"] = turn["single_action"]
        if decisions:
            item["decisions"] = turn.get("decisions", [])
        item["shown"] = [{"kind": kind, "text": words} for op, kind, words in turn.get("page", ())
                         if op not in unshown and kind != "listed_price"]
        out.append(item)
    return out[-I["recent_inputs"]["turns"]:]


def _words(text):
    return " " + " ".join(re.findall(r"\w+", text.casefold())) + " "


# (c160) These kinds can describe a scene or a conversation without proposing a material action.
NEEDS_EFFECT = {"look", "talk", "search", "show", "board", "leave_conversation", "other"}
REFERENTS = {"destination", "target", "ware", "item", "seek", "ability"}


def decision_of(step, place):
    from engine.actions import told
    approach = getattr(step, "approach", "")
    quarry = getattr(step, "_quarry_subjects", None)
    if quarry is not None and not approach:
        approach = {"search": "follow_the_groups_tracks", "attack": "attack_the_group", "ability": "use_another_ability_on_the_group"}.get(step.kind, "")
    if approach in {"inspect_quarry", "need_sight"}:
        approach = ""
    if step.kind in NEEDS_EFFECT and not (step.force or step.mark or approach):
        return None
    spec = told(step.kind)                             # (f886) the row the reader was told: a forage's seek with the key on
    slots = set(spec.fills) & REFERENTS
    if spec.targeted:
        slots.add("target")
    choice = {"kind": step.kind}
    if approach:
        # (c172) A watch or an approach can spend time and provoke a fight even when its catalog kind is look.
        choice.update(approach=approach, quarry=list(quarry or ()), **{"from": place})
        slots.update(("destination", "ability"))
    if approach == "attentive_watch":
        watch = step.choice
        limit = I["recent_inputs"]["input_chars"]
        choice["watch"] = dict(quarry=watch.quarry, until_rest=watch.until_rest,
                               duration_source=excerpt(watch.duration_source, limit),
                               concealment_source=excerpt(watch.concealment_source, limit))
        if not watch.quarry:
            choice["quarry"] = []
    for slot in sorted(slots - set(spec.unread)):
        if value := getattr(step, slot):
            choice[slot] = excerpt(value.casefold(), I["recent_inputs"]["input_chars"])
    if step.kind in {"move", "explore"}:
        choice["from"] = place
    if step.kind == "wait":
        choice.update(wait_minutes=step.wait_minutes, wait_until=step.wait_until)
    if "count" in spec.fills and "count" not in spec.unread:
        choice["count"] = step.count
    if step.force:
        choice["force"] = True
    if step.mark:
        choice["mark"] = excerpt(step.mark.casefold(), I["recent_inputs"]["input_chars"])
    return choice


def same_choice(prior, proposed, current, minutes):
    if prior["kind"] != proposed["kind"] or prior.get("from") != proposed.get("from"):
        return False
    if prior["kind"] == "wait":
        from engine import clock, questions
        # (c160) A different timing escapes corroboration only when the current line itself asks for that length.
        before = prior.get("wait_until") or prior.get("wait_minutes")
        now = proposed.get("wait_until") or proposed.get("wait_minutes")
        if before and now and before != now and not questions.asks(current):
            duration = clock.minutes_until(minutes, now) if proposed.get("wait_until") else now
            remainder = questions.after_wait_opening(current)
            if remainder and clock.said_hours(remainder, minutes) == duration and clock.stated(current, minutes) == duration:
                return False
    if any(prior.get(k) and proposed.get(k) and prior[k] != proposed[k] for k in REFERENTS):
        return proposed.get("count", 1) > 1 and prior.get("count") == proposed["count"]
    return True


def repeats_choice(plan, history, place, current, minutes):
    previous = [choice for turn in history for choice in turn.get("decisions", ())]
    for step in plan.actions:
        proposed = decision_of(step, place)
        if proposed and any(same_choice(prior, proposed, current, minutes) for prior in previous):
            return True
    return False


def copied(plan, history, current):
    """A proposed deed's own words came from a prior input or page instead of this submission."""
    if not history:
        return False
    current = _words(current)
    past = [_words(text) for turn in history for text in [turn["submitted"], *(s["text"] for s in turn["shown"])]]
    for step in plan.actions:
        for words in (getattr(step, "source", ""), step.summary, step.speech if step.kind == "talk" else ""):
            phrase = _words(words)
            if not phrase.strip() or phrase in current:
                continue
            if phrase in past or (len(phrase.split()) > 1 and any(phrase in earlier for earlier in past)):
                return True
    return False


def last_watch(history):
    if history and history[-1].get("attempted_kind") == "look":
        decisions = history[-1].get("decisions", [])
        if len(decisions) == 1 and "elapsed" in decisions[0]:
            return decisions[0].get("watch")


def repeat_of_last(plan, history, current, check, place):
    if len(plan.actions) != 1 or plan.dropped or getattr(check, "repeat_clause", "").strip() != current.strip():
        return False
    step, previous = plan.actions[0], history[-1]
    if step.kind != previous.get("attempted_kind") or "…" in previous["submitted"]:
        return False
    decisions = previous.get("decisions", [])
    if decisions:
        prior, proposed = decisions[-1], decision_of(step, place)
        if proposed is None or any(proposed.get(k) != prior.get(k) for k in {*REFERENTS, "kind", "from", "force", "mark", "approach", "quarry"}):
            return False
        if proposed.get("approach") == "attentive_watch":
            if proposed.get("watch") != prior.get("watch") or "elapsed" not in prior:
                return False
            if proposed["watch"]["duration_source"]:
                step._repeat_minutes = prior["elapsed"]
        elif (step.kind == "wait" and not proposed.get("approach")) or proposed.get("approach") == "shadow":
            if not prior.get("elapsed"):
                return False
            step._repeat_minutes = prior["elapsed"]
        elif "count" in prior:
            step.count = prior["count"]
        return True
    return copied(plan, [dict(previous, shown=[])], current)


class CurrentReference(BaseModel):
    step: int = Field(ge=1)
    slot: Literal["target", "destination", "item", "ware", "seek", "ability"]
    words: str


def bind_references(contextual, check, current, history, available):
    """Carry only the referent of a deed independently requested now, never its effects or quantity."""
    if [s.kind for s in contextual.actions] != [s.kind for s in check.actions]:
        return []
    references = getattr(check, "references", ())
    prior = [_words(s) for turn in history for s in [turn["submitted"], *(p["text"] for p in turn["shown"])]]
    offered = _words(available)
    bound = []
    for ref in references:
        if ref.step > len(check.actions) or sum((r.step, r.slot) == (ref.step, ref.slot) for r in references) != 1:
            continue
        step, first = check.actions[ref.step - 1], contextual.actions[ref.step - 1]
        clause = getattr(step, "source", "") or current
        value = getattr(first, ref.slot)
        present = getattr(step, ref.slot)
        if (ref.words.strip() and _words(ref.words) in _words(clause) and (not present or _words(present) == _words(ref.words))
                and value and any(_words(value) in source for source in [offered, *prior])):
            setattr(step, ref.slot, value)
            bound.append({**ref.model_dump(), "value": value})
    return bound


def independent_contract(base):
    class CurrentInput(base):
        repeat_clause: str = ""
        references: list[CurrentReference] = Field(default_factory=list)

        @classmethod
        def model_json_schema(cls, *args, **kwargs):
            shape = base.model_json_schema(*args, **kwargs)
            return {**shape, "properties": {**shape["properties"], "repeat_clause": {"type": "string"},
                                           "references": {"type": "array", "items": CurrentReference.model_json_schema()}},
                    "required": [*shape.get("required", []), "repeat_clause", "references"]}

    CurrentInput.__name__ = base.__name__
    return CurrentInput
