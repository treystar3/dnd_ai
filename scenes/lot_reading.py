"""(f1235) "Which one: 1. ... or 2. ...?" stands and the next line is no plain answer: the ordinary reading says which of them each step is done with."""
from functools import lru_cache
from typing import Union, get_args

from pydantic import Field, create_model

KINDS = ("use", "drop", "discard", "pick_up", "give", "store", "retrieve", "sell")     # the deeds that take the piece picked


@lru_cache(maxsize=32)
def step_type(base):
    return create_model("Which" + base.__name__, __base__=base, which=(str, Field(default="", exclude_if=lambda value: not value)))


def choices(asked: dict) -> list[str]:
    """What a step may say of them: each as the question numbers it, a number past them (a third of two is never one of the two), or none."""
    offered = [f"{i}. {label}" for i, label in enumerate(asked["data"]["labels"], 1)]
    return [*offered, *(f"{i}. not offered" for i in range(len(offered) + 1, max(9, len(offered) + 1) + 1)), "none of these"]


def picked(step, asked: dict) -> int | None:
    """The place, from 0, of the one a step names, in its slot or as its item; -1 for a number past them; None for none of them."""
    d, which = asked["data"], getattr(step, "which", "")
    if step.kind not in KINDS:
        return None
    if not which:
        offered = choices(asked)[:len(d["lots"])]
        whole = [label if not any(label in other for other in d["labels"] if other != label) else "" for label in d["labels"]]
        return next((i for i in range(len(offered)) if step.item and step.item in (offered[i], whole[i])), None)
    n = which.partition(".")[0]
    return None if not n.isdigit() else int(n) - 1 if 1 <= int(n) <= len(d["lots"]) else -1


def differ(one, other, asked: dict) -> bool:
    """Two readings of the one line that put different pieces to a deed: neither is taken."""
    def named(plan):
        return {(step.kind, at) for step in plan.actions if (at := picked(step, asked)) is not None}
    a, b = named(one), named(other)
    return any(at != other_at for _, at in a - b for _, other_at in b - a)


def instructions(asked: dict) -> str:
    return (f"\nTHE GAME JUST ASKED about \"{asked['data']['text']}\": {asked['question']} Read only what the player has typed now. "
            "Words that only point to one of the numbered things answer the game, and are said to nobody: they ask for the same deed, done with that one. "
            "When a step is done with one of the numbered things, set which to it, however they point to it. "
            "Leave which empty for a step about any other thing.")


def contract(base, asked: dict):
    item, = get_args(base.model_fields["actions"].annotation)
    variants = Union[tuple(step_type(step) for step in (get_args(item) or (item,)))]
    places = ["", *choices(asked)]

    class WithWhich(base):
        actions: list[variants]

        @classmethod
        def model_json_schema(cls, *args, **kwargs):
            shape = base.model_json_schema(*args, **kwargs)
            for definition in shape.get("$defs", {}).values():
                fields = definition.get("properties", {})
                if {"kind", "summary", "target"} <= fields.keys():
                    fields["which"] = {"enum": places}
            return shape

    WithWhich.__name__ = base.__name__
    return WithWhich
