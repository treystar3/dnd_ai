"""Recognition limits for enrolled campaigns (c209)."""
from pathlib import Path

from core import yamlio

PATH = Path(__file__).resolve().parents[1] / "data" / "rules" / "action_contracts.yaml"
LIMITS = yamlio.safe_load(PATH.read_text(encoding="utf-8"))


def problems():
    keys = {"occurrences", "search_depth", "bindings", "choices"}
    if not isinstance(LIMITS, dict) or set(LIMITS) != keys:
        return ["action_contracts.yaml needs occurrence, depth, binding and choice limits"]
    if any(type(value) is not int or value < 1 for value in LIMITS.values()):
        return ["action_contracts.yaml limits must be positive whole numbers"]
    if LIMITS["occurrences"] > 15 or LIMITS["choices"] > LIMITS["bindings"]:
        return ["action_contracts.yaml exceeds the turn size or its binding budget"]
    return []
