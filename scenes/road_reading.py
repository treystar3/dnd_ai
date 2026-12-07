"""Bind an aid attempt read by the ordinary interpreter to the need this actor can reach."""
from functools import lru_cache
import unicodedata
from typing import Literal, Union, get_args

from pydantic import BaseModel, Field, create_model

from engine import road_rescue
from engine.names import cap_first


class RoadFields(BaseModel):
    road_option: Literal["", "attempt_aid"] = Field(default="", exclude_if=lambda value: not value)
    method_source: str = Field(default="", exclude_if=lambda value: not value)
    road_method: Literal["", "plain", "unusual"] = Field(default="", exclude_if=lambda value: not value)


@lru_cache(maxsize=16)
def step_type(base):
    # (c210) A road choice keeps the original step's validators and its scene-specific fields.
    return create_model("Road" + base.__name__, __base__=(base, RoadFields))


def plan_line(ws, actor_id, step, cut=lambda v: v):
    """(c210) A step that selects the option offered now, as the audit is shown it: the holder as named here, the need, the method."""
    if not getattr(step, "road_option", ""):
        return ""
    offered = road_rescue.option(ws, actor_id)
    if (not offered or step.road_option != offered["id"]
            or step.target != offered["holder"] or not (label := road_rescue.holder_label(ws, actor_id, offered))):
        return ""
    method = " ".join((step.method_source or "").split())
    return f'attempt to relieve {label}\'s need ("{cut(offered["need"])}") by: ' + (f'"{cut(method)}"' if method else "no stated method")


def instructions(option, label=""):
    condition = f" The visible need has condition id {option['condition']}." if option["condition"] else ""
    holder = f"{label} (id {option['holder']})" if label else option["holder"]   # (c210) the id is the reader's handle; the label is the scene's
    return (f"\nROAD OPTION {option['id']}: attempt to relieve this need. Holder: {holder}. "
            f"Need: {option['need']}\n{condition} For a present attempt by the player using their own method to relieve "
            "this need, choose kind other, set road_option to attempt_aid, target to the holder, and copy the complete "
            "method clause verbatim to method_source, including qualifications and punctuation. Set road_method to "
            "plain for unqualified help or straightforward effort against the predicament, unusual when the specific "
            "technique, tools, prerequisites or proposed effects need their own judgment. Preserve the method. "
            "A mention, question, conditional offer or unrelated act does not select this option; read it normally.")


def contract(base):
    item, = get_args(base.model_fields["actions"].annotation)
    variants = tuple(step_type(step) for step in (get_args(item) or (item,)))
    road_actions = Union[variants]

    class WithRoadOption(base):
        actions: list[road_actions]

        @classmethod
        def model_json_schema(cls, *args, **kwargs):
            shape = base.model_json_schema(*args, **kwargs)
            for definition in shape.get("$defs", {}).values():
                fields = definition.get("properties", {})
                if {"kind", "summary", "target"} <= fields.keys():
                    fields["road_option"] = {"enum": ["", "attempt_aid"]}
                    fields["method_source"] = {"type": "string"}
                    fields["road_method"] = {"enum": ["", "plain", "unusual"]}
            return shape

    WithRoadOption.__name__ = base.__name__
    return WithRoadOption


def bind(actions, actor_id, offered, submitted):
    for step in actions:
        if getattr(step, "road_option", ""):
            step._road_binding = (actor_id, offered["stop"], offered["holder"], offered["condition"], submitted)


_PLAIN = str.maketrans({"‘": "'", "’": "'", "‚": "'", "‛": "'", "ʼ": "'", "“": '"', "”": '"', "„": '"', "‟": '"'})


def _words(line):
    # (c210) Anything not a letter, number or mark separates words, inside a token as at its edge, the same for copy and line.
    folded = unicodedata.normalize("NFC", unicodedata.normalize("NFC", line or "").casefold()).translate(_PLAIN)
    return "".join(c if unicodedata.category(c)[0] in "LNM" else " " for c in folded).split()


def quoted(copy, text):
    """True when the copy's words are a contiguous run of whole words of the input."""
    # (c210) A reader's faithful copy may drop the leading "I" or the full stop; a paraphrase or a fragment of a word still fails.
    want, have = _words(copy), _words(text)
    return bool(want) and any(have[i:i + len(want)] == want for i in range(len(have) - len(want) + 1))


def fits(ws, actor_id, step, text):
    offered = road_rescue.option(ws, actor_id)
    if not offered or offered["helped"]:
        return False
    binding = (actor_id, offered["stop"], offered["holder"], offered["condition"], text)
    # (c210) A repair, stale option or incomplete quotation cannot charge a different rule.
    return (getattr(step, "_road_binding", None) == binding and step.road_option == offered["id"]
            and step.kind == "other" and step.target == offered["holder"] and bool(text.strip())
            and quoted(step.method_source, text) and not (step.force or step.checks or step.mark or step.speech
                                                     or step.item or step.ability or step.destination or step.ware)
            and (not offered["condition"] or bool(step.road_method)
                 or ws.names_road_aid(actor_id, offered["holder"], offered["need"], text)))


def narrator_scene(ws, actor_id, place, event):
    road = ws.player_of(actor_id).road
    if not road or road.get("id") != place.id or not (aid := road.get("aid")):
        return place, event
    option = road_rescue.option(ws, actor_id)
    # (c210) Pending is told by the scenery and the holder's doing, in both arms.
    if option and not option["helped"]:
        return place, event
    arrival_scenery = road.get("place", {}).get("visible", ())
    # (c210) The scene supplied by the encounter described arrival; once helped, or with the holder gone, it describes no need.
    place = place.model_copy(update={"visible": [line for line in place.visible if line not in arrival_scenery]})
    if not option or not (label := road_rescue.holder_label(ws, actor_id, option)):
        return place, event
    condition = aid.get("condition") or {}
    cause = condition.get("removed") or {}
    if (condition.get("holder") == option["holder"] and condition.get("incarnation") == option["stop"]
            and cause.get("kind") == "attempt" and cause.get("actor") and cause.get("operation")):
        state = f"{cap_first(label)} has been helped. The earlier need is resolved. Earlier need (past only): {option['need']}"
    else:
        # (c210) A native aid receipt records assistance; it cannot certify a separate physical effect.
        arrival = " ".join(arrival_scenery)
        state = (f"The road recorded help for {label}. The earlier need itself has no confirmed resolution. "
                 f"At arrival the need was: {option['need']}" + (f" The scene at arrival (past only): {arrival}" if arrival else ""))
    # (c210) The status is a fact of the scene, named as the people list names the holder, never a tail on the event.
    return place.model_copy(update={"visible": [*place.visible, state]}), event
