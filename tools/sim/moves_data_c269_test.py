"""(c269) A malformed moves table reaches the game's startup diagnostics."""
import importlib
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
from engine import data_check, holding

read_text = Path.read_text


def missing_moves(path, *args, **kwargs):
    if path.name == "moves.yaml":
        return "other: []\n"
    return read_text(path, *args, **kwargs)


with patch.object(Path, "read_text", missing_moves):
    try:
        importlib.reload(holding)
        errors = data_check.check()
    except KeyError as exc:
        raise AssertionError("A missing moves key must be reported by the data check") from exc
assert any("moves.yaml missing route" in msg for msg in errors), errors
print("ok   missing moves key is reported by the startup check")
